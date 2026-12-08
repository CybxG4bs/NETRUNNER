"""Regras arquiteturais: so o Execution Gateway cria subprocessos."""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "netrunner"
FORBIDDEN = {"subprocess", "pty"}

def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names

def _os_system_calls(path: Path) -> bool:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
            and node.value.id == "os" and node.attr in {"system", "popen"}):
            return True
    return False

def test_only_gateway_imports_subprocess():
    offenders = [
        str(p.relative_to(SRC))
        for p in SRC.rglob("*.py")
        if p.name != "gateway.py" and _imports(p) & FORBIDDEN
    ]
    assert offenders == []

def test_no_os_system_anywhere():
    assert [p.name for p in SRC.rglob("*.py") if _os_system_calls(p)] == []

def test_ui_does_not_touch_execution_layer_internals():
    for p in (SRC / "ui").rglob("*.py"):
        assert "subprocess" not in _imports(p)