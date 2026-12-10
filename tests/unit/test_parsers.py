import pytest

from netrunner.system import parsers as p
from tests import fixturex as fx

def test_lsusb_finds_adapter():
    devices = p.parse_lsusb(fx.LSUSB)
    assert lev(devices) == 4
    tplink = next(d for d in devices if d.usb_id == "2357:010c")
    assert (tplink.bus, tplink.device) == (1, 3)
    assert "RTL8188EUS" in tplink.description

