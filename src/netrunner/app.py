"""Ponto de entrada e composicao das dependencias."""

from __future__ import annotations

import argparse
import sys

from netrunner import __version__
from netrunner.config.logging_setup import audit_event, setup_logging
from netrunner.config.paths import data_dir, db_path, logs_dir
from netrunner.config.platform import PlatformInfo, detect_platform
from netrunner.execution.allowlist import DEFAULT_ALLOWLIST
from netrunner.execution.gateway import ExecutionGateway
from netrunner.storage.database import Database


def run_check(info: PlatformInfo, gateway: ExecutionGateway) -> int:
    """Verificacao somente-leitura do ambiente (sem GUI). Util via SSH/terminal."""
    print(f"NETRUNNER {__version__}")
    print(f"Plataforma : {info.summary}")
    print(f"Dados      : {data_dir()}")
    print("Ferramentas:")
    for name, path in sorted(gateway.available_tools().items()):
        print(f"  [{'OK' if path else '--'}] {name:<15} {path or 'nao encontrada'}")
    return 0

def run_gui(info: PlatformInfo) -> int:
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print("PySide6 nao instalado. Execute. pip install -e \".[dev]\"", file=sys.stderr)
        return 2
    from netrunner.ui.main_window import MainWindow

    app = QApplication(sys.argv[:1])
    window = MainWindow(info)
    window.show()
    return app.exec()

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="netrunner")
    parser.add_argument("--check", action="store_true", help="verifica o ambiente e sai")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    setup_logging(logs_dir(), console=False)
    info = detect_platform()
    gateway = ExecutionGateway(DEFAULT_ALLOWLIST)

    with Database(db_path()) as db:
        db.migrate()
        db.record_activity("app.start", f"NETRUNNER {__version__} iniciado ({info.system})")
        audit_event("app.start", version=__version__, platform=info.system, root=info.is_root)
        if args.check:
            return run_check(info, gateway)
        return run_gui(info)