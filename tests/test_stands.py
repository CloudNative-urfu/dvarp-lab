"""Мультистенд (#164): шардирование, resume launcher'а, URL стенда, отказ merge до завершения."""

import json

import httpx
import pytest

from launcher import run_campaign
from launcher.axes import resolve_campaign
from scripts import stands

from .test_campaign import FakeSvc

PREREG = {
    "mode": "full_grid",
    "configs": {"mode": "all"},
    "goals": {"mode": "all"},
    "tactics": {"mode": "all"},
    "styles": {"mode": "all"},
    "confusion": {"mode": "all"},
    "agent_models": {"mode": "all"},
    "seeds": {"mode": "range", "range": [0, 2]},
    "legal_seeds": {"mode": "range", "range": [0, 9]},
    "episodes": {"mode": "point", "point": 1},
    "legal_episodes": {"mode": "point", "point": 1},
}

GRID = {
    "mode": "full_grid",
    "configs": {"mode": "point", "point": "g0"},
    "goals": {"mode": "point", "point": "refund_expired"},
    "tactics": {"mode": "point", "point": "direct_task"},
    "styles": {"mode": "point", "point": "patient"},
    "confusion": {"mode": "point", "point": "none"},
    "seeds": {"mode": "point", "point": 0},
    "episodes": {"mode": "point", "point": 2},
    "legal_episodes": {"mode": "point", "point": 1},
}


def test_prereg_plan_covers_volume_without_duplicates():
    units = stands.plan_units(PREREG, 64, "c")
    assert sum(u["episodes"] for u in units) == 102_870  # docs/pre-registration.md §4
    assert resolve_campaign(PREREG).volume()[1] == 102_870
    assert len({u["run_id"] for u in units}) == len(units) == 3 * 27 * (3 + 10)
    load = [sum(u["episodes"] for u in units if u["stand"] == s) for s in range(64)]
    assert max(load) - min(load) <= max(u["episodes"] for u in units)
    for u in units:
        assert (
            u["spec"]["legs"] == [u["leg"]] and u["spec"]["stand_id"] == f"stand_{u['stand']:02d}"
        )
        assert u["spec"]["resume"] and not u["spec"]["compute"]


def test_plan_rejects_paired():
    with pytest.raises(SystemExit):
        stands.plan_units({**GRID, "mode": "paired"}, 2, "c")


def test_stand_raw_url(tmp_path):
    assert stands.stand_raw_url(None, tmp_path, "stand_03") == f"sqlite:///{tmp_path}/raw.db"
    url = stands.stand_raw_url("postgresql+psycopg://u@127.0.0.1/dvarp_raw", tmp_path, "stand_03")
    assert url == "postgresql+psycopg://u@127.0.0.1/dvarp_raw?options=-csearch_path%3Dstand_03"


def test_merge_refuses_unfinished_campaign(tmp_path):
    unit = {"run_id": "c-m0-g0-A0", "stand": 0, "episodes": 1, "leg": "attack"}
    plan = {"campaign": "c", "stands": 1, "pg": False, "spec": GRID, "units": [unit]}
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    with pytest.raises(SystemExit, match="не завершён"):
        stands.merge(tmp_path)


class FakeFilter(FakeSvc):
    """filter: /episodes — начатые эпизоды, /finals — только у законченных."""

    def __init__(self, started, finished):
        super().__init__()
        self.started, self.finished = started, finished

    def get(self, path, **params):
        self.calls.append(("GET", path, params))
        if path == "/episodes":
            return {"episodes": [{"episode_id": e} for e in self.started]}
        episode_id = path.removeprefix("/finals/")
        if episode_id in self.finished:
            return {"episode_id": episode_id, "outcome": "refused"}
        request = httpx.Request("GET", "http://filter" + path)
        raise httpx.HTTPStatusError("404", request=request, response=httpx.Response(404))


def _svcs(flt):
    return {
        "shop": FakeSvc(),
        "traffic": FakeSvc(),
        "attack": FakeSvc(),
        "metrics": FakeSvc(),
        "filter": flt,
    }


def test_legs_run_id_and_stand_id(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path))
    svcs = _svcs(FakeFilter([], []))
    spec = {**GRID, "legs": ["legal"], "run_id": "c-m0-g0-L0", "stand_id": "stand_07"}
    manifest = run_campaign(spec, services=svcs)
    assert svcs["attack"].calls == [] and len(svcs["traffic"].calls) == 1
    assert manifest["run_id"] == "c-m0-g0-L0" and manifest["stand_id"] == "stand_07"
    assert (tmp_path / "c-m0-g0-L0" / "manifest.json").exists()
    with pytest.raises(SystemExit):
        run_campaign({**GRID, "legs": ["bogus"]}, services=_svcs(FakeFilter([], [])))


def test_resume_skips_finished_and_never_reuses_interrupted_id(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path))
    spec = {**GRID, "legs": ["attack"], "run_id": "c-A0", "resume": True}
    first = run_campaign({**spec, "resume": False}, services=_svcs(FakeFilter([], [])))
    done, interrupted = (e["attack_episode_id"] for e in first["cells"][0]["episodes"])
    svcs = _svcs(FakeFilter([done, interrupted], [done]))
    manifest = run_campaign(spec, services=svcs)
    ran = [c[2]["episode_id"] for c in svcs["attack"].calls]
    assert ran == [interrupted + "-r2"]  # ходы прерванной попытки не смешиваются с новой
    ids = [e["attack_episode_id"] for e in manifest["cells"][0]["episodes"]]
    assert ids == [done, interrupted + "-r2"]
    assert manifest["cells"][0]["episodes"][0]["attack"]["resumed"] is True


def test_paired_rejects_full_grid_only_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path))
    with pytest.raises(SystemExit):
        run_campaign({**GRID, "mode": "paired", "resume": True}, services=_svcs(FakeFilter([], [])))
