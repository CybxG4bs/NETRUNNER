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

@pytest.mark.parametrize(
    "mac",
    [
        "aa-bb-cc-dd-ee-ff",
        "aa:bb:cc:dd:ee",
        "gg:bb:cc:dd:ee:ff",
        "aa:bb:cc:dd:ee:ff\n",
        "aa:bb:cc:dd:ee:ff;id",
    ],
)
def test_mac_invalid(mac):
    with pytest.raises(ValidationError):
        validate_mac(mac)

@pytest.mark.parametrize("value,expected", [(1, 1), ("6", 6), (11, 11)])
def test_channel_valid(value, expected):
    assert validate_channel(value) == expected

@pytest.mark.parametrize("value", [0, -1, 197, "abc", "6; id", None, True])
def test_channel_invalid(value):
    with pytest.raises(ValidationError):
        validate_channel(value)

def test_reject_option_like():
    assert reject_option_like("abc") == "abc"
    with pytest.raises(ValidationError):
        reject_option_like("--help")

def test_path_within(tmp_path):
    inside = tmp_path / "sub" / "file.cap"
    assert validate_path_within(inside, tmp_path) == inside.resolve()
    with pytest.raises(ValidationError):
        validate_path_within(tmp_path / ".." / "escape", tmp_path)
        