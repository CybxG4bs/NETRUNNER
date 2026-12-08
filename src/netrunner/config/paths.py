"""Diretorios de dados do aplicativo (logs, banco, capturas, relatorios)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_DIR_NAME = "netrunner"

def data_dir() -> Path:
    """Diretorio base de dados. Pode ser sobrescrito com NETRUNNER_HOME."""
    override = os.environ.get("NETRUNNER_HOME")
    if override:
        return Path(override)
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local) / APP_DIR_NAME
    xdg = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local"/ "share")
    return Path(xdg) / APP_DIR_NAME

def ensure_private_dir(path: Path) -> Path:
    """Cria o diretorio e, em sistemas POSIX, restringe o acesso ao dono (0700)."""
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "posix":
        os.chmod(path, 0o700)
    return path

def logs_dir() -> Path:
    return ensure_private_dir(data_dir() / "logs")

def db_path() -> Path:
    ensure_private_dir(data_dir())
    return data_dir() / "netrunner.db"