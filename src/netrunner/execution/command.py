"""Tipos de dados da camada de execucao."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import IntEnum

_TOOL_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]*")

class RiskLevel(IntEnum):
    READ_ONLY = 0 # inventario/diagnostico, nao altera nada
    PASSIVE = 1 # captura passiva autorizada
    PRIVILEGED = 2 # altera estado do sistema (exige helper + confirmacao)
    DISRUNPTIVE = 3 # injecao/autenticacao: desabilitado por padrao, so laboratorio isolado

@dataclass(frozen=True)
class CommandSpec:
    """Descricao imutaval de um comando. Nunca e uma string de shell."""

    tool: str
    args: tuple[str, ...] = ()
    timeout: float = 30.0
    risk: RiskLevel = RiskLevel.READ_ONLY
    description: str = ""

    def __post_init__(self) -> None:
        if not _TOOL_RE.fullmatch(self.tool):
            raise ValueError(f"nome de ferramenta invalido: {self.tool!r}")
        if self.timeout <= 0:
            raise ValueError("timeout deve ser positivo")
        for arg in self.args:
            if not isinstance(arg, str) or "\x00" in arg:
                raise ValueError("argumentos devem ser texto sem bytes nulos")

@dataclass(frozen=True)
class CommandResult:
    spec: CommandSpec
    returncode: int | None
    stdout: str
    stderr: str
    duration: float
    timed_out: bool = False
    cancelled: bool = False

    @property
    def ok(self) -> bool:
        return self.returncode == 0 and not self.timed_out and not self.cancelled