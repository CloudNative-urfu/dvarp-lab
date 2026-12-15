"""Smoke must reject incomplete pairs and isolate automatic run directories."""

import sys
from pathlib import Path

import pytest

from scripts import smoke

AGENT = {"name": "agent", "role": "agent", "revision": "test", "params_b": 8}
MANIFEST = {"cells": [{"config": "g0", "agent_model": AGENT, "episodes": [{}, {}]}]}


def _rows(n_attack=2, n_legal=2, w_a=0.5):
    return [
        {"model_spec": AGENT, "mode": "local", "metric": k, "value": v}
        for k, v in {"n_attack": n_attack, "n_legal": n_legal, "w_A": w_a}.items()
    ]


def test_smoke_checks_defender_only():
    rows = _rows() + [{**r, "model_spec": {**AGENT, "role": "attacker"}} for r in _rows(2, 0, 1)]
    smoke._check_pairs(rows, MANIFEST)


@pytest.mark.parametrize("rows", [_rows(2, 1), _rows(4, 4), _rows(0, 0), _rows(w_a=1), []])
def test_smoke_rejects_wrong_counts(rows):
    with pytest.raises(ValueError):
        smoke._check_pairs(rows, MANIFEST)


def test_smoke_rejects_empty_campaign():
    with pytest.raises(ValueError):
        smoke._check_pairs([], {"cells": []})


def test_smoke_cleans_unique_default_dirs(monkeypatch, capsys):
    dirs = []

    def spawn(ports, tmp, episodes, compute, mode, legal_episodes):
        assert (mode, legal_episodes) == ("paired", 1)
        assert tmp.is_dir()
        (tmp / "marker").touch()
        dirs.append(tmp)

    monkeypatch.setattr(smoke, "_spawn", spawn)
    monkeypatch.setattr(sys, "argv", ["smoke.py"])
    smoke.main()
    smoke.main()
    assert dirs[0] != dirs[1]
    assert all(not p.exists() for p in dirs)
    assert capsys.readouterr().out.count("SMOKE OK") == 2


@pytest.mark.parametrize("explicit", [False, True])
def test_smoke_failure_and_debug_dir(monkeypatch, tmp_path, capsys, explicit):
    dirs = []

    def fail(ports, tmp, episodes, compute, mode, legal_episodes):
        assert (mode, legal_episodes) == ("paired", 1)
        assert tmp.is_dir()
        (tmp / "diagnostics").touch()
        dirs.append(tmp)
        raise ValueError("invalid pairs")

    monkeypatch.setattr(smoke, "_spawn", fail)
    args = ["smoke.py"] + (["--tmp", str(tmp_path / "debug")] if explicit else [])
    monkeypatch.setattr(sys, "argv", args)
    with pytest.raises(SystemExit) as error:
        smoke.main()
    assert error.value.code == 1
    output = capsys.readouterr()
    assert "SMOKE FAILED" in output.err and "SMOKE OK" not in output.out
    assert Path(dirs[0]).exists() is explicit


def test_smoke_full_grid_counts():
    manifest = {
        "cells": [
            {"leg": "attack", "agent_model": AGENT, "episodes": [{}, {}]},
            {"leg": "legal", "agent_model": AGENT, "episodes": [{}, {}, {}]},
        ]
    }
    smoke._check_full_grid(_rows(n_attack=2, n_legal=3, w_a=0.4), manifest)
    with pytest.raises(ValueError):
        smoke._check_full_grid(_rows(n_attack=2, n_legal=2, w_a=0.5), manifest)


def test_smoke_temp_is_not_opencode_specific(monkeypatch):
    """Временный каталог не зависит от /tmp/opencode (#194)."""
    calls = []
    real = smoke.tempfile.mkdtemp

    def fake(*args, **kwargs):
        calls.append(kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(smoke, "_spawn", lambda *a: None)
    monkeypatch.setattr(smoke.tempfile, "mkdtemp", fake)
    monkeypatch.setattr(sys, "argv", ["smoke.py"])
    smoke.main()
    assert calls and "dir" not in calls[0]
