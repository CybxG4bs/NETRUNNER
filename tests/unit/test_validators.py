import pytest

from netrunner.security.validators import (
    ValidationError,
    reject_option_like,
    validate_channel,
    validate_interface_name,
    validate_mac,
    validate_path_within,
)

@pytest.mark.parametrize("name", ["wlan0", "wlan0mon", "wlx00c0ca123456", "eth0.100"])
def test_interface_valid(name):
    assert validate_interface_name(name) == name

@pytest.mark.parametrize(
    "name",
    ["", "-wlan0", "wlan; id", "wlan0\n", "a b", "$(id)", "x" * 16, "wlan0|cat", 123, None],
)
def test_interface_invalid(name):
    with pytest.raises(ValidationError):
        validate_interface_name(name)

def test_mac_normalizes():
    assert validate_mac("aa:bb:cc:dd:ee:ff") == "AA:BB:CC:DD:EE:FF"

@pytest.mark.parametrize("mac", ["aa-bb-cc-dd-ee-ff", "aa:bb:cc:dd:ee", "gg:bb:cc:dd:ee:ff", "aa:bb:cc:dd:ee:ff\n", "aa:bb:cc:dd:ee:ff;id"])
def test_mac_invalid(mac):
    with pytest.raises(ValidationError):
        validate_mac(mac)