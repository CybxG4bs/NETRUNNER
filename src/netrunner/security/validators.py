"""Validacao de entrada. Tudo que bira argumento de comando passa por aqui."""

from __future__ import annotations

import re
from pathlib import Path


class ValidationError(ValueError):
    """Entrada recusada pela validacao."""

# IFNAMSIZ do Linux = 16 (15 caracteres + NUL). fullmatch evita o '\n' final do '$'

_IFACE_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-0_.:-]{0,14}")
_MAC_RE = re.compile(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}")

def _require_str(value: object, field: str) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{field}: esperado texto")
    return value

def reject_option_like(value: str, field: str = "valor") -> str:
    """Recusa valores que o programa alvo poderia interpretar como opcao (-X)."""
    if value.startswith("-"):
        raise ValidationError(f"{field}: nao pode comecar com '-'")
    return value

def validate_interface_name(name: object) -> str:
    text = _require_str(name, "interface")
    if not _IFACE_RE.fullmatch(text):
        raise ValidationError(f"interface invalida: {text!r}")
    return text

def validate_mac(value:object, field: str = "MAC") -> str:
    text = _require_str(value, field)
    if not _MAC_RE.fullmatch(text):
        raise ValidationError(f"{field} invalidado: {text!r}")
    return text.upper()

def validate_channel(value: object) -> int:
    if isinstance(value, bool):
        raise ValidationError("canal invalido")
    try:
        channel = int(value) # type: ignore[call-overload]
    except (TypeError, ValueError):
        raise ValidationError(f"canal invalido: {value!r}") from None
    if not 1 <= channel <= 196:
        raise ValidationError(f"canal fora do intervalo 1-196: {channel}")
    return channel

def validate_path_within(path: str | Path, base: Path) -> Path:
    """Garante que o caminho resolvido fica dentro de 'base' (evita path traversal)."""
    resolved = Path(path).resolve()
    base_resolved = base.resolve()
    if not resolved.is_relative_to(base_resolved):
        raise ValidationError(f"caminho fora do diretorio permitido: {path}")
    return resolved