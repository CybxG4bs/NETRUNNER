"""Analisadores (parsers) da saida de ferramentas do sistema.

Sao funcoes puras: recebem texto e devolvem modelos de dominio. Nao executam nada, entao podem ser testados no Windows com saidas reais gravadas do Kali.
Entrada inesperada resulta em lista/dicionario vazio, nunca em Excecao"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from netrunner.domain.adapter import (
    DriverInfo,
    KernelModule,
    NmDevice,
    RfkillEntry,
    UsbBinding,
    UsbDevice,
    WirelessInterface,
)

_LSUSB_RE = re.compile(r"Bus (\d+) Device (\d+): ID ([0-9a-fA-F]{4}):([0-9a-fA-F]{4})\s*(.*)")
_TREE_BUS_RE = re.compile(r"^/:\s+Bus (\d+)\.")
_TREE_DEV_RE = re.compile(r"Port \d+: Dev (\d+), If (\d+), Class=(.*?), Driver=([^,]*)")
_RFKILL_HEAD_RE = re.compile(r"^(\d+):\s*(\S+):\s*(.+)$")

def parse_lsusb(text: str) -> list[UsbDevice]:
    """`lsusb` : uma linha por dispositivo USB."""
    devices: list[UsbDevice] = []
    for line in text.splitlines():
        m = _LSUSB_RE.match(line.strip())
        if m:
            devices.append(
                UsbDevice(int(m[1]), int(m[2]), m[3].lower(), m[4].lower(), m[5].strip())
            )
    return devices

def parse_lsusb_tree(text: str) -> list(UsbBinding):
    """`lsusb -t`: qual driver assumiu cada interface USB (`[none]` vira None)."""
    bindings: list[UsbBinding] = []
    bus: int | None = None
    for line in text.splitlines():
        m_bus = _TREE_BUS_RE.match(line)
        if m_bus:
            bus = int(m_bus[1])
            continue
        m = _TREE_DEV_RE.search(line)
        if m and bus is not None:
            driver = m[4].strip()
            bindings.append(
                UsbBinding(
                    bus=bus,
                    device=int(m[1]),
                    interface=int(m[2]),
                    usb_class=m[3].strip(),
                    driver=None if driver in ("", "[none]") else driver,
                )
            )
    return bindings

def parse_lsmod(text: str) -> list[KernelModule]:
    """`lsmod`: modulos do kernel carregados."""
    modules: list[KernelModule] = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 3 or parts[0] == "Module":
            continue
        try:
            size = int(parts[1])
        except ValueError:
            continue
        used_by: tuple[str, ...] = ()
        if len(parts) > 3:
            used_by = tuple(p for p in parts[3].split(",") if p and p != "-")
        modules.append(KernelModule(parts[0], size, used_by))
    return modules

def parse_ethtool_driver(text: str) -> DriverInfo | None:
    """`ethtool -i <interface>`: driver, versao e barramento."""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip().lower()] = value.strip()
    driver = fields.get("driver")
    if not driver:
        return None
    return DriverInfo(driver, fields.get("version", ""), fields.get("bus-info", ""))

def parse_iw_dev(text: str) -> list[WirelessInterface]:
    """`iw dev`: interfaces Wi-Fi existentes."""
    entries: list[dict[str, str]] = []
    phy = ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("phy#"):
            phy = "phy" + line[4:]
        elif line.startswith("Interface "):
            entries.append({"phy": phy, "name": line.split(None)[1]})
        elif entries:
            key, _, value = line.partition(" ")
            if key in ("ifindex", "addr", "type"):
                entries[-1][key] = value.strip()
    result: list[WirelessInterface] = []
    for e in entries:
        try:
            ifindex: int | None = int(e["ifindex"]) if "ifindex" in e else None
        except ValueError:
            ifindex = None
        result.append(WirelessInterface(e["phy"], e["name"], ifindex, e.get("addr"), e.get("type")))
    return result

def parse_iw_modes(text: str) -> dict[str, tuple[str, ...]]:
    """`iw list`: modos de interface suportados por cada phy (ex.: monitor).
    Aceita a saida completa ou so o trecho filtrado com  greep (neste caso o phy fica com nome vazio).
    """

    result:dict[str, list[str]] = {}
    phy = ""
    in_modes = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("Wiphy "):
            phy = line.split()[1] if len(line.split()) > 1 else ""
            in_modes = False
        elif line.startswith("Supported interface modes:"):
            in_modes = True
            result.setdefault(phy, [])
        elif in_modes:
            if line.startswith("* "):
                result[phy].append(line[2:].strip())
            else:
                in_modes = False
    return {name: tuple(modes) for name, modes in result.items()}

def parse_rfkill(text: str) -> list[RfkillEntry]:
    """`rfkill list`: bloqueios por software/hardware."""
    raw_entries: list[dict[str, Any]] = []
    for raw in text.splitlines():
        line = raw.strip()
        m = _RFKILL_HEAD_RE.match(line)
        if m:
            raw_entries.append(
                {"index": int(m[1]), "name": m[2], "description": m[3].strip(), "soft": False, "hard": False}
            )
        elif raw_entries:
            key, _, value = line.partition(":")
            if key == "Soft blocked":
                raw_entries[-1]["soft"] = value.strip() == "yes"
            elif key == "Hard blocked":
                raw_entries[-1]["hard"] = value.strip() == "yes"
    return [
        RfkillEntry(e["index"], e["name"], e["description"], e["soft"], e["hard"])
        for e in raw_entries
    ]

def parse_systemctl_is_active(units: Sequence[str], text: str) -> dict[str, str]:
    """`systemctl is-active a b c`: uma linha de estado por unidade, na ordem."""
    states = [line.strip() for line in text.splitlines() if line.strip()]
    return {unit: (states[i] if i < len(states) else "unknown") for i, unit in enumerate(units)}