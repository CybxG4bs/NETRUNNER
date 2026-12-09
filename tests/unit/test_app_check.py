from netrunner.app import main


def test_check_runs_without_gui(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("NETRUNNER_HOME", str(tmp_path))
    assert main(["--check"]) == 0
    out = capsys.readouterr().out
    assert "NETRUNNER" in out and "Ferramentas" in out
    assert (tmp_path / "netrunner.db").exists()
    assert (tmp_path / "logs" / "audit.jsonl").exists()