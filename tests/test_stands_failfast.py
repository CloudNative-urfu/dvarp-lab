import json
import sys
from unittest.mock import MagicMock, Mock

import pytest

from lab.chain import Chain
from scripts import stands

from .test_stands import GRID


def record(event):
    return {"episode_id": "e", "raw": {"events": [event]}}


@pytest.mark.parametrize(
    "event",
    [
        {"kind": "llm_call", "data": {"error": "LLMUnavailable"}},
        {"kind": "note", "data": {"what": "model_error"}},
        {"kind": "guard_signal", "data": {"signal": "error"}},
    ],
)
def test_failure_scan_handles_partial_lines_and_only_new_records(tmp_path, event):
    stand = stands.Stand(0, tmp_path, 9500, None)
    path = stand.dir / "raw" / "chain.jsonl"
    path.parent.mkdir(parents=True)
    offsets = {}
    chain = Chain(path)
    chain.append(record({"kind": "note", "data": {"what": "model_limit"}}))
    assert stands.model_failure([stand], offsets) is None
    good_offset = offsets[path]
    line = json.dumps({"payload": record(event)})
    with path.open("a") as f:
        f.write(line[:20])
    assert stands.model_failure([stand], offsets) is None
    assert offsets[path] == good_offset
    with path.open("a") as f:
        f.write(line[20:] + "\n")
    assert stands.model_failure([stand], offsets) == {
        "stand": "stand_00",
        "episode_id": "e",
        "kind": event["kind"],
    }
    assert stands.model_failure([stand], offsets) is None
    assert stands.model_failure([stand], {}) is not None


def test_failfast_cleans_up_and_refuses_merge_even_if_workers_already_finished(
    tmp_path, monkeypatch
):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps(GRID))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "stands",
            "--stands",
            "1",
            "--dir",
            str(tmp_path),
            "--spec",
            str(spec),
            "--stop-on-model-error",
        ],
    )
    monkeypatch.setattr(stands, "preflight", lambda *a: [])
    monkeypatch.setattr(stands, "create_schemas", lambda *a: None)
    monkeypatch.setattr(stands.Stand, "start", lambda s: None)
    monkeypatch.setattr(stands.Stand, "wait_healthy", lambda s: None)
    stopped = []
    monkeypatch.setattr(stands.Stand, "stop", lambda s: stopped.append(s.i))
    monkeypatch.setattr(stands.signal, "signal", lambda *a: None)
    merge = Mock()
    monkeypatch.setattr(stands, "merge", merge)

    def run(stand, units, retries, stop):
        path = stand.dir / "raw" / "chain.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        Chain(path).append(record({"kind": "llm_call", "data": {"error": "LLMUnavailable"}}))
        for unit in units:
            unit["status"] = "done"

    monkeypatch.setattr(stands, "run_stand", run)
    with pytest.raises(SystemExit, match="model error"):
        stands.main()
    assert stopped == [0]
    merge.assert_not_called()
    assert (tmp_path / "model-failures.jsonl").exists()
    assert Chain(tmp_path / "stand_00/raw/chain.jsonl").verify() == []


@pytest.mark.parametrize("available,blocked", [(4623, True), (4624, False)])
def test_strict_ram_reserves_one_gib_before_start(tmp_path, monkeypatch, available, blocked):
    monkeypatch.setattr(
        stands.Path, "read_text", lambda *a, **k: f"MemAvailable: {available * 1024} kB"
    )
    monkeypatch.setattr(stands.pins, "check", list)
    monkeypatch.setattr(stands.nominal, "check_customer_model", list)
    monkeypatch.setattr(stands.nominal, "remote_endpoints", list)
    monkeypatch.setattr(stands.socket, "socket", MagicMock())
    monkeypatch.setattr(stands.shutil, "disk_usage", lambda root: Mock(free=100 * 2**30))
    monkeypatch.setattr(stands.resource, "getrlimit", lambda *a: (65536, 65536))
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    group = [stands.Stand(i, tmp_path, 9500, None) for i in range(8)]
    problems = stands.preflight(group, tmp_path, True)
    assert any("RAM" in p for p in problems) is blocked
