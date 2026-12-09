import sys
import threading
import time

import pytest

from netrunner.execution.command import CommandSpec, RiskLevel
from netrunner.execution.gateway import (
    CancelToken,
    ExecutionGateway,
    PolicyViolation,
    ToolNotAllowed,
    ToolNotFound,
)


@pytest.fixture
def events():
    return []

@pytest.fixture
def gateway(events):
    def audit(event, **fields):
        events.append((event, fields))

    return ExecutionGateway(
        {"py": sys.executable, "ghost": "nr-binario-inexistente-xyz"}, audit=audit
    )

def py(code, *extra, timeout=10.0, risk=RiskLevel.READ_ONLY):
    return CommandSpec("py", ("-c", code, *extra), timeout=timeout, risk=risk)

def test_runs_and_captures_output(gateway):
    result = gateway.run(py("print('ola')"))
    assert result.ok and result.stdout.strip() == "ola"

def test_returncode_propagates(gateway):
    result = gateway.run(py("import sys; sys.exit(3)"))
    assert result.returncode == 3 and not result.ok

def test_no_shell_interpretation(gateway):
    payload = "a; echo pwned && whoami | cat $(id)"
    result = gateway.run(py("import sys; print(sys.argv[1])", payload))
    assert result.stdout.strip() == payload

def test_unknown_tool_not_allowed(gateway):
    with pytest.raises(ToolNotAllowed):
        gateway.run(CommandSpec("rm", ("-rf", "/")))

def test_missing_binary(gateway):
    with pytest.raises(ToolNotFound):
        gateway.run(CommandSpec("ghost"))

@pytest.mark.parametrize("risk", [RiskLevel.PRIVILEGED, RiskLevel.DISRUNPTIVE])
def test_policy_blocks_high_risk_and_audits(gateway, events, risk):
    with pytest.raises(PolicyViolation):
        gateway.run(py("print(1)", risk=risk))
    assert events[-1][0] == "command.denied"

def test_timeout_kills_process(gateway):
    start = time.monotonic()
    result = gateway.run(py("import time; time.sleep(30)", timeout=0.5))
    assert result.timed_out and not result.ok
    assert time.monotonic() - start < 10

def test_cancel(gateway):
    token = CancelToken()
    threading.Timer(0.3, token.cancel).start()
    result = gateway.run(py("import time; time.sleep(30)", timeout=30), cancel=token)
    assert result.cancelled and not result.ok

def test_audit_records_start_and_end(gateway, events):
    gateway.run(py("print(1)"))
    names = [e[0] for e in events]
    assert names == ["command.start", "command.end"]

def test_invalid_spec_rejected():
    with pytest.raises(ValueError):
        CommandSpec("bad tool; id")
    with pytest.raises(ValueError):
        CommandSpec("py", ("a\x00b",))
    with pytest.raises(ValueError):
        CommandSpec("py", timeout=0)