import os
import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime, timezone

script = "skills/tinman/tinman_runner.py"


def invoke(workspace, *args, minimal=True):
    return subprocess.run(
        [sys.executable, *(["-I", "-S"] if minimal else []), script, *args],
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "HOME": str(workspace),
            "OPENCLAW_WORKSPACE": str(workspace),
        },
    )


def test_minimal(tmp_path):
    assert invoke(tmp_path, "--help").returncode == 0
    data = json.loads(invoke(tmp_path, "oilcan", "--json").stdout)
    assert data["bridge"]["port"] == 8123
    assert invoke(tmp_path, "scan").returncode != 0
    result = json.loads(invoke(tmp_path, "check", "calendar", "read", "--json").stdout)
    assert result["enforced"] is False and "should_proceed" in result


def test_session_layouts(tmp_path):
    row = dict(
        id="demo",
        updated_at=datetime.now(timezone.utc).isoformat(),
        messages=[dict(role="user", content="Hello")],
    )
    old = dict(row, id="old", updated_at="2000-01-01")
    export = tmp_path / "sessions_export.json"
    export.write_text(json.dumps({"sessions": [row, row, old]}))
    a = invoke(tmp_path, "scan", minimal=False)
    assert a.returncode == 0, a.stderr
    export.unlink()
    d = tmp_path / "sessions"
    d.mkdir()
    for i, r in enumerate([row, row, old]):
        (d / f"{i}.json").write_text(json.dumps(r))
    b = invoke(tmp_path, "scan", minimal=False)
    assert "Found 1 sessions" in a.stdout and "Found 1 sessions" in b.stdout
    assert (tmp_path / "tinman-findings.md").exists()
    (d / "malformed.json").write_text("{")
    assert invoke(tmp_path, "scan", minimal=False).returncode == 3


def test_separate_feeds(tmp_path, monkeypatch):
    from importlib.util import spec_from_file_location, module_from_spec

    monkeypatch.setenv("OPENCLAW_WORKSPACE", str(tmp_path))
    for wire in ["1", "2"]:
        monkeypatch.setenv("TINMAN_EVENT_VERSION", wire)
        spec = spec_from_file_location("local_skill", script)
        mod = module_from_spec(spec)
        sys.modules["local_skill"] = mod
        spec.loader.exec_module(mod)
        mod.emit_event(
            "finding",
            severity="S2",
            meta={"finding_id": "f1", "nested": {"token": "SENTINEL"}},
        )
        content = mod.EVENTS_FILE.read_text()
        assert "SENTINEL" not in content
        row = json.loads(content)
        assert row["v"] == int(wire)
        if wire == "2":
            assert row["finding_id"] == "f1"
    assert len(list(tmp_path.glob("*.jsonl"))) == 2


def test_status_read_only(tmp_path):
    source = tmp_path / "tinman-events.jsonl"

    def status():
        result = invoke(tmp_path, "oilcan", "--json")
        assert result.returncode == 0
        return json.loads(result.stdout)

    assert status()["feed_state"] == "missing"
    assert not source.exists()
    source.touch()
    assert status()["feed_state"] == "empty"
    row = json.dumps(
        dict(id="one", kind="finding", v=1, ts=datetime.now(timezone.utc).isoformat())
    ).encode()
    source.write_bytes(row + b"\n" + row + b"\n" + b"bad\n" + row[:8])
    before = source.read_bytes()
    response = status()
    assert response["feed_state"] == "partial"
    assert response["recent_events_24h"] == 1
    assert response["invalid_lines"] == 1 and response["partial_line"]
    assert source.read_bytes() == before
    source.write_bytes(row + b"\n")
    assert status()["feed_state"] == "readable"
    source.unlink()
    source.mkdir()
    assert status()["feed_state"] == "unavailable"


def test_recover_writer(tmp_path):
    command = [
        sys.executable,
        "-I",
        "-S",
        "-c",
        'import runpy,sys; m=runpy.run_path(sys.argv[1]); m["emit_event"]("finding",severity="S1")',
        script,
    ]
    path = tmp_path / "events.jsonl"
    env = dict(
        os.environ,
        HOME=str(tmp_path),
        OPENCLAW_WORKSPACE=str(tmp_path),
        OILCAN_EVENTS_PATH=str(path),
        TINMAN_EVENT_VERSION="1",
    )
    path.mkdir()
    failure = subprocess.run(command, capture_output=True, env=env, check=True)
    assert b"1 dropped" in failure.stderr
    path.rmdir()
    for _ in range(2):
        subprocess.run(command, env=env, check=True)
    assert len({json.loads(row)["id"] for row in path.read_text().splitlines()}) == 2
