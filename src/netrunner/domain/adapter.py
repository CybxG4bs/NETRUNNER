"""Modelos de dominio do inventario de adaptadores Wi-Fi (puros, sem I/O)."""

from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class UsbDevice:
    bus: int
    device: int
    vendor_id: str
    