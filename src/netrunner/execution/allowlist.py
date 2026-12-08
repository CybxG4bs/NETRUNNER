"""Executaveis que o NETRUNNER pode chamar: nome logico -> nome do binario."""

DEFAULT_ALLOWLIST: dict[str, str] = {
    "airmon-ng": "airmon-ng",
    "airodump-ng": "airodump-ng",
    "aireplay-ng": "aireplay-ng",
    "aircrack-ng": "aircrack-ng",
    "packetforge-ng": "packetforge-ng",
    "airolib-ng": "airolib-ng",
    "wpaclean": "wpaclean",
    "john": "john",
    "iw": "iw",
    "ip": "ip",
    "lsusb": "lsusb",
    "lspci": "lspci",
    "ethtool": "ethtool",
}