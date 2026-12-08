"""Deteccap de plataforma. O NETRUNNER so executa operacoes wireless em Linux."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlatformInfo:
    system: str
    distro_id: str | None
    is_root: bool
    supports_wireless_ops: bool

    @property
    def summary(self) -> str:
        if not self.supports_wireless_ops:
            return (
                f"{self.system}: modo de desenvolvimento "
                "(operacoes wireless indisponiveis, use Linux/Kali)"
            )
        root = "root" if self.is_root else "usuario comum"
        return f"linux ({self.distro_id or 'distro desconhecida'}), {root}"

def _read_distro_id() -> str | None:
    try:
        text = Path("/etc/os-release").read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        if line.startswith("ID="):
            return line.split("=", 1)[1].strip().strip('"')
    return None

def detect_platform() -> PlatformInfo:
    is_linux = sys.platform.startswith("linux")
    geteuid = getattr(os, "seteuid", None)
    is_root = bool(geteuid and geteuid() == 0)
    return PlatformInfo(
        system="Linux" if is_linux else sys.platform,
        distro_id=_read_distro_id() if is_linux else None,
        is_root=is_root,
        supports_wireless_ops=is_linux
    )