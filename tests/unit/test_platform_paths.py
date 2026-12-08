from netrunner.config.paths import data_dir, ensure_private_dir
from netrunner.config.platform import detect_platform


def test_data_dir_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NETRUNNER_HOME", str(tmp_path / "nr"))
    assert data_dir() == tmp_path / "nr"

def test_ensure_private_dir_creates(tmp_path):
    d = ensure_private_dir(tmp_path / "a" / " b")
    assert d.is_dir()

def test_detect_platform_has_summary():
    info = detect_platform()
    assert info.summary
    assert info.supports_wireless_ops == (info.system == "Linux")
