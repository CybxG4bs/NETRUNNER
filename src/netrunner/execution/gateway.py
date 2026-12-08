"""Execution Gateway: UNICO ponto da aplicacao que cria subprocessos.

Garantias:
- shell=False e argumentos sempre em lista (sem concatenacao de comandos);
- somente executaveis da allowlist, resolvidos para caminho absoluto;
- politica de risco (DISRUPTIVE/PRIVILEGED bloqueados por padrao);
- timeout, cancelamento cooperativo e encerramento do grupo de processos;
- auditoria de inicio, fim e negacoes.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from netrunner.config.logging_setup import audit_event
from netrunner.execution.command import CommandResult, CommandSpec, RiskLevel

AuditFn = Callable[..., None]


class ExecutionError(Exception):
    """Erro base da camada de execucao."""


class ToolNotAllowed(ExecutionError):
    """Ferramenta fora da allowlist."""


class ToolNotFound(ExecutionError):
    """Ferramenta permitida, mas nao instalada."""


class PolicyViolation(ExecutionError):
    """Comando acima do nivel de risco permitido."""


@dataclass(frozen=True)
class ExecutionPolicy:
    # Padrao: no maximo captura passiva. PRIVILEGED sera tratado pelo helper (Fase 4).
    max_risk: RiskLevel = RiskLevel.PASSIVE


class CancelToken:
    def __init__(self) -> None:
        self._event = threading.Event()

    def cancel(self) -> None:
        self._event.set()

    def is_set(self) -> bool:
        return self._event.is_set()


def _terminate(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    posix = sys.platform != "win32"
    try:
        if posix:
            os.killpg(proc.pid, signal.SIGTERM)
        else:
            proc.terminate()
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        if posix:
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
        proc.wait()
    except ProcessLookupError:
        pass


class ExecutionGateway:
    def __init__(
        self,
        allowlist: Mapping[str, str],
        policy: ExecutionPolicy | None = None,
        audit: AuditFn = audit_event,
        max_output_bytes: int = 1_000_000,
    ) -> None:
        self._allowlist = dict(allowlist)
        self._policy = policy or ExecutionPolicy()
        self._audit = audit
        self._max_output = max_output_bytes

    # ---- consulta ----
    def resolve(self, tool: str) -> str | None:
        """Caminho absoluto do executavel, ou None se nao instalado."""
        if tool not in self._allowlist:
            raise ToolNotAllowed(f"ferramenta fora da allowlist: {tool}")
        return shutil.which(self._allowlist[tool])

    def available_tools(self) -> dict[str, str | None]:
        return {name: shutil.which(binary) for name, binary in self._allowlist.items()}

    # ---- execucao ----
    def run(self, spec: CommandSpec, cancel: CancelToken | None = None) -> CommandResult:
        exe = self.resolve(spec.tool)  # pode levantar ToolNotAllowed
        if spec.risk > self._policy.max_risk:
            self._audit("command.denied", tool=spec.tool, args=list(spec.args),
                        risk=spec.risk.name, reason="risco acima da politica")
            raise PolicyViolation(
                f"{spec.tool}: risco {spec.risk.name} bloqueado pela politica atual"
            )
        if exe is None:
            self._audit("command.not_found", tool=spec.tool)
            raise ToolNotFound(f"{spec.tool} nao esta instalado")

        argv = [exe, *spec.args]
        self._audit("command.start", tool=spec.tool, exe=exe, args=list(spec.args),
                    risk=spec.risk.name, description=spec.description)
        start = time.monotonic()
        popen_kwargs: dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "shell": False,
        }
        if sys.platform != "win32":
            popen_kwargs["start_new_session"] = True
        proc = subprocess.Popen(argv, **popen_kwargs) #noqa: S603

        deadline = start + spec.timeout
        out = err = b""
        timed_out = cancelled = False
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    cancelled = True
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    timed_out = True
                    break
                try:
                    out, err = proc.communicate(timeout=min(0.1, remaining))
                    break
                except subprocess.TimeoutExpired:
                    continue
            if timed_out or cancelled:
                _terminate(proc)
                try:
                    out, err = proc.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    out, err = b"", b""
        finally:
            _terminate(proc)

        result = CommandResult(
            spec=spec,
            returncode=proc.returncode,
            stdout=self._decode(out),
            stderr=self._decode(err),
            duration=time.monotonic() - start,
            timed_out=timed_out,
            cancelled=cancelled,
        )
        self._audit("command.end", tool=spec.tool, returncode=result.returncode,
                    duration=round(result.duration, 3), timed_out=timed_out,
                    cancelled=cancelled)
        return result

    def _decode(self, data: bytes) -> str:
        return data[: self._max_output].decode("utf-8", errors="replace")