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
