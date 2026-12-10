"""Modelos de dominio do inventario de adaptadores Wi-Fi (puros, sem I/O)."""

from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class UsbDevice:
    bus: int
    device: int
    vendor_id: str
    product_id: str
    description: str

    @property
    def usb_id(self) -> str:
        return f"{self.vendor_id}:{self.product_id}"

@dataclass(frozen=True)
class KernelModule:
    name: str
    size: int
    used_by: tuple[str, ...]

@dataclass(frozen=True)
class NmDevice:
    device: str
    type: str
    state: str
    connection: str | None

@dataclass(frozen=True)
class RfkillEntry:
    index: int
    name: str
    description: str
    soft_blocked: bool
    hard_blocked: bool