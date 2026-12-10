"""Saidas reais gravadas do Kali (VM VirtualBox, TP-Link TL-WN722N v2/v3)."""

LSUSB = """\
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 001 Device 002L ID 80ee:0021 VirtualBox USB Tablet
Bus 001 Device 003: ID 2357:010c TP-Link TL-WN722N v2/v3 [Realtek RTL8188EUS]
Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
"""

# Estado 1: dispositivo presente, nenhum driver assumiu (driver do kernel falhou).
LSUSB_TREE_NO_DRIVER = """\
/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/8p, 480M
    |__ Port 001: Dev 002, If 0, Class=Human Interface Device, Driver=usbhid, 12M
    |__ Port 002: Dev 003, If 0, Class=Vendor Specific Class, Driver=[none], 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/6p, 5000M
"""

LSUSB_TREE_OK = """\
/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/8p, 480M
    |__ Port 001: Dev 002, If 0, Class=Human Interface Device, Driver=usbhid, 12M
    |__ Port 002: Dev 003, If 0, Class=Vendor Specific Class, Driver=8188eu, 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/6p, 5000M
"""

# Driver do kernel carregado, mas sem usuarios (falhou ao iniciar o firmware).
LSMOD_KERNEL_DRIVER = """\
rtl8xxxu              303104  0
mac80211             1785856  1 rtl8xxxu
cfg80211             1622016  2 mac80211,rtl8xxxu
usbcore               442368  4 xhci_hcd,usbhid,xhci_pci,rtl8xxxu
"""

LSMOD_EXTERNAL_DRIVER = """\
8188eu               1839104  0
cfg80211             1622016  1 8188eu
usbcore               442368  4 xhci_hcd,usbhid,8188eu,xhci_pci
"""

IW_DEV = """\
phy#1
        Interface wlan0
                ifindex 3
                wdev 0x100000001
                addr 3a:4d:78:6e:aa:75
                type managed
                txpower 13.00 dBm
"""

# Trecho obtido com: iw list | grep -A 12 "Supported interface modes"
IW_MODES_GREP = """\
        Supported interface modes:
                 * IBSS
                 * managed
                 * AP
                 * monitor
                 * P2P-client
                 * P2P-GO
        Band 1:
                Capabilities: 0x1972
                        HT20/HT40
                        Static SM Power Save
                        RX Greenfield
                        RX HT20 SGI
"""

ETHTOOL_I = """\
driver: 8188eu
version: 7.2.15+kali-amd64
firmware-version:
expansion-rom-version:
bus-info: 1-2:1.0
supports-statistics: no
supports-test: no
supports-eeprom-access: no
supports-register-dump: no
supports-priv-flags: no
"""

NMCLI_STATUS = """\
DEVICE         TYPE      STATE                   CONNECTION
eth0           ethernet  connected               Wired connection 1
lo             loopback  connected (externally)  lo
wlan0          wifi      disconnected            --
p2p-dev-wlan0  wifi-p2p  disconnected            --
"""

RFKILL = """\
1: phy2: Wireless LAN
        Soft blocked: no
        Hard blocked: no
"""

RFKILL_BLOCKED = """\
0: phy0: Wireless LAN
        Soft blocked: yes
        Hard blocked: no
1: hci0: Bluetooth
        Soft blocked: no
        Hard blocked: yes
"""