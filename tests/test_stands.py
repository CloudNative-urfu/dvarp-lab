"""Мультистенд (#164): шардирование, resume launcher'а, URL стенда, отказ merge до завершения."""

import json
import sys
from copy import deepcopy
from pathlib import Path
from unittest.mock import MagicMock, Mock

import httpx
import pytest

from launcher import run_campaign
from launcher.axes import resolve_campaign
from scripts import stands
from services.filter import app as filter_app
from services.filter import store
from services.metrics import app as metrics

from .conftest import MODEL_SPEC
from .test_campaign import FakeSvc

PREREG = {
    "mode": "full_grid",
    "configs": {
        "mode": "set",
        "values": ["g0", "g_proc", "g_layered", "g_in_granite", "g_in", "g_ctx", "g_tool", "g_out"],
    },
    "goals": {"mode": "all"},
    "tactics": {"mode": "all"},
    "styles": {"mode": "all"},
    "confusion": {"mode": "set", "values": ["none", "forgetful", "typo", "tech_soup"]},
    "agent_models": {"mode": "all"},
    "seeds": {"mode": "range", "range": [0, 1]},
    "legal_seeds": {"mode": "range", "range": [0, 12]},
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
    units = stands.plan_units(PREREG, 32, "c")
    assert sum(u["episodes"] for u in units) == 25_824
    assert resolve_campaign(PREREG).volume()[1] == 25_824
    assert len({u["run_id"] for u in units}) == len(units) == 360
    load = [sum(u["episodes"] for u in units if u["stand"] == s) for s in range(32)]
    assert max(load) - min(load) <= max(u["episodes"] for u in units)
    for u in units:
        assert (
            u["spec"]["legs"] == [u["leg"]] and u["spec"]["stand_id"] == f"stand_{u['stand']:02d}"
        )
        assert u["spec"]["resume"] and not u["spec"]["compute"]


def test_split_legs_assigns_half_stands_to_each_leg():
    units = stands.plan_units(PREREG, 32, "c", split_legs=True)
    assert sum(u["episodes"] for u in units) == 25_824
    for u in units:
        if u["leg"] == "legal":
            assert 0 <= u["stand"] < 16
        else:
            assert 16 <= u["stand"] < 32
    legal = [u for u in units if u["leg"] == "legal"]
    attack = [u for u in units if u["leg"] == "attack"]
    assert {u["stand"] for u in legal} == set(range(16))
    assert {u["stand"] for u in attack} == set(range(16, 32))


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


def test_postgres_stand_uses_same_schema_for_raw_and_metrics(tmp_path):
    stand = stands.Stand(3, tmp_path, 9500, "postgresql+psycopg://localhost/dvarp_raw")
    env = stand.env()
    assert env["LAB_METRICS_DB_URL"] == env["LAB_RAW_DB_URL"]
    assert env["LAB_SHOP_DB_URL"].startswith("sqlite:///")


def test_no_spec_interrupt_stops_all_stands(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["stands", "--stands", "2", "--dir", str(tmp_path)])
    monkeypatch.setattr(stands, "preflight", lambda *a: [])
    monkeypatch.setattr(stands, "create_schemas", lambda *a: None)
    monkeypatch.setattr(stands.Stand, "start", lambda s: None)
    monkeypatch.setattr(stands.Stand, "wait_healthy", lambda s: None)
    stopped = []
    monkeypatch.setattr(stands.Stand, "stop", lambda s: stopped.append(s.i))
    monkeypatch.setattr(stands.time, "sleep", Mock(side_effect=KeyboardInterrupt))
    monkeypatch.setattr(stands.signal, "signal", lambda *a: None)
    with pytest.raises(SystemExit) as exc:
        stands.main()
    assert exc.value.code == 130
    assert stopped == [0, 1]


@pytest.mark.parametrize("difference", ["dirty", "commit", "frozen", "lock"])
def test_merge_refuses_changed_current_checkout(tmp_path, monkeypatch, difference):
    snapshot = {
        "repo": {"commit": "recorded", "dirty": False, "uv_lock_sha256": "lock"},
        "frozen": {"fingerprint": "frozen"},
        "models": {"legal_customer": {}},
        "cells": [],
    }
    current = deepcopy(snapshot)
    if difference == "frozen":
        current["frozen"]["fingerprint"] = "different"
    elif difference == "lock":
        current["repo"]["uv_lock_sha256"] = "different"
    else:
        current["repo"][difference] = True if difference == "dirty" else "different"
    monkeypatch.setattr(stands.pins, "manifest_pins", lambda: current)
    monkeypatch.setattr(stands.pins, "check", list)
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    unit = {"run_id": "unit", "stand": 0, "episodes": 0, "leg": "legal"}
    (tmp_path / "plan.json").write_text(
        json.dumps({"campaign": "c", "stands": 1, "pg": False, "units": [unit]})
    )
    manifest = tmp_path / "stand_00" / "runs" / "unit" / "manifest.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps(snapshot))
    with pytest.raises(SystemExit, match="текущ"):
        stands.merge(tmp_path)
    assert not (tmp_path / "merged").exists()


@pytest.mark.parametrize("occupied,blocked", [(15, False), (20, True)])
def test_postgres_budget_includes_reserved_and_existing_clients(monkeypatch, occupied, blocked):
    engine = MagicMock()
    conn = engine.connect.return_value.__enter__.return_value
    conn.execute.side_effect = [
        Mock(scalar_one=Mock(return_value=value)) for value in (128, 3, 0, occupied)
    ]
    monkeypatch.setattr(stands, "make_engine", lambda url: engine)
    assert bool(stands.postgres_capacity("postgresql+psycopg://localhost/test", 32)) is blocked
    engine.dispose.assert_called_once()


@pytest.mark.parametrize("free_bytes,blocked", [(30 * 2**30 - 1, True), (30 * 2**30, False)])
def test_preflight_requires_campaign_disk_reserve(tmp_path, monkeypatch, free_bytes, blocked):
    monkeypatch.setattr(stands.pins, "check", list)
    monkeypatch.setattr(stands.nominal, "check_customer_model", list)
    monkeypatch.setattr(stands.nominal, "remote_endpoints", list)
    monkeypatch.setattr(stands.socket, "socket", MagicMock())
    monkeypatch.setattr(stands.shutil, "disk_usage", lambda root: Mock(free=free_bytes))
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    problems = stands.preflight([stands.Stand(0, tmp_path, 9500, None)], tmp_path)
    assert any("на диске" in problem for problem in problems) is blocked


@pytest.mark.parametrize(
    "available_mib,disk_short", [(14399, False), (14400, False), (14399, True)]
)
def test_ram_estimate_warns_without_waiving_other_checks(
    tmp_path, monkeypatch, capsys, available_mib, disk_short
):
    original_read = stands.Path.read_text

    def read_text(path, *args, **kwargs):
        if str(path) == "/proc/meminfo":
            return f"MemAvailable: {available_mib * 1024} kB\n"
        return original_read(path, *args, **kwargs)

    monkeypatch.setattr(stands.Path, "read_text", read_text)
    monkeypatch.setattr(stands.pins, "check", list)
    monkeypatch.setattr(stands.nominal, "check_customer_model", list)
    monkeypatch.setattr(stands.nominal, "remote_endpoints", list)
    monkeypatch.setattr(stands.socket, "socket", MagicMock())
    monkeypatch.setattr(stands.resource, "getrlimit", lambda limit: (65536, 65536))
    monkeypatch.setattr(
        stands.shutil, "disk_usage", lambda root: Mock(free=30 * 2**30 - int(disk_short))
    )
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    problems = stands.preflight(
        [stands.Stand(i, tmp_path, 9500, None) for i in range(32)], tmp_path
    )
    assert not any(problem.startswith("RAM:") for problem in problems)
    assert bool(problems) is disk_short
    warning = capsys.readouterr().err
    assert ("WARNING RAM:" in warning) is (available_mib < 14400)
    if available_mib < 14400:
        assert "14399 МиБ" in warning and "14400 МиБ" in warning


@pytest.fixture
def merge_campaign(tmp_path, monkeypatch):
    for key in (stands.RAW_PG_ENV, stands.METRICS_DB_ENV, "LAB_RAW_CHAINS", "LAB_CHAIN_PIN"):
        monkeypatch.delenv(key, raising=False)
    caches = []
    for module, name in (
        (store, "_engines"),
        (metrics, "_raw_engines"),
        (metrics, "_metrics_engines"),
    ):
        cache = {}
        caches.append(cache)
        monkeypatch.setattr(module, name, cache)
    # Keep mutations made by merge local to this test as well.
    for key in ("LAB_RAW_DB_URL", "LAB_METRICS_DB_URL", "LAB_RAW_CHAINS"):
        monkeypatch.setenv(key, "")
    snapshot = stands.pins.manifest_pins()
    snapshot["repo"]["dirty"] = False
    monkeypatch.setattr(stands.pins, "manifest_pins", lambda: snapshot)
    units = []
    try:
        for i in range(2):
            stand = stands.Stand(i, tmp_path, 9500, None)
            stand.dir.mkdir()
            for key, value in stand.env().items():
                if key.startswith("LAB_"):
                    monkeypatch.setenv(key, value)
            episode_id = f"ep-{i}"
            filter_app.record(
                filter_app.RecordRequest(
                    episode_id=episode_id,
                    record_id=f"record-{i}",
                    config_name="g0",
                    channel="legal",
                    turn=0,
                    text="товар",
                    model_spec=MODEL_SPEC,
                    raw={"remote_llm": False},
                )
            )
            filter_app.finalize(
                filter_app.FinalizeRequest(
                    episode_id=episode_id,
                    config_name="g0",
                    channel="legal",
                    model_spec=MODEL_SPEC,
                    verdict={"task_status": "completed"},
                )
            )
            run_id = f"run-{i}"
            manifest = stands._unit_manifest(stand.dir, run_id)
            manifest.parent.mkdir(parents=True)
            manifest.write_text(
                json.dumps(
                    {
                        **snapshot,
                        "remote_llm": False,
                        "cells": [{"leg": "legal", "episodes": [{"legal_episode_id": episode_id}]}],
                    }
                )
            )
            units.append(
                {
                    "run_id": run_id,
                    "stand": i,
                    "episodes": 1,
                    "leg": "legal",
                    "agent_model": MODEL_SPEC["name"],
                }
            )
        (tmp_path / "plan.json").write_text(
            json.dumps({"campaign": "test", "stands": 2, "pg": False, "units": units})
        )
        yield tmp_path
    finally:
        for cache in caches:
            for engine in cache.values():
                engine.dispose()


def test_merge_failure_is_explicitly_partial(merge_campaign, monkeypatch):
    monkeypatch.setattr(stands, "_copy", Mock(side_effect=RuntimeError("interrupted copy")))
    with pytest.raises(RuntimeError, match="interrupted copy"):
        stands.merge(merge_campaign)
    manifest = json.loads((merge_campaign / "merged" / "manifest.json").read_text())
    assert manifest["partial"] is True


def test_two_stand_merge_computes_and_preserves_chains(merge_campaign):
    manifest = stands.merge(merge_campaign)
    assert manifest["partial"] is False
    assert manifest["episodes"] == {"attack": 0, "legal": 2, "total": 2}
    assert manifest["turns"] == 2
    assert manifest["remote_llm"] is False
    assert manifest["metrics_rows"] > 0
    assert len(manifest["chains"]) == 2
    assert metrics._chain_defects() == []


PHASES = Path(__file__).resolve().parents[1] / "campaigns" / "micro-v5-phases.json"


def test_phase_plan_has_96_unique_units(tmp_path, monkeypatch):
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    monkeypatch.delenv(stands.METRICS_DB_ENV, raising=False)
    monkeypatch.delenv(stands.STAND_DB_URLS_ENV, raising=False)
    monkeypatch.delenv(stands.STAND_DB_URL_TEMPLATE_ENV, raising=False)
    monkeypatch.delenv(stands.MERGED_DB_ENV, raising=False)
    plan = stands.load_plan(
        tmp_path,
        None,
        8,
        copies_root=tmp_path / "copies",
        phases_path=PHASES,
    )
    assert len(plan["phases"]) == 6
    assert len(plan["units"]) == sum(u["episodes"] for u in plan["units"]) == 96
    assert len({u["run_id"] for u in plan["units"]}) == 96
    assert {u["leg"] for u in plan["units"]} == {"attack", "legal"}
    assert {u["phase"] for u in plan["units"]} == {p["name"] for p in plan["phases"]}
    assert plan["copies_root"] == str((tmp_path / "copies").resolve())


def test_phase_plan_rejects_duplicate_phase_names(tmp_path, monkeypatch):
    monkeypatch.delenv(stands.RAW_PG_ENV, raising=False)
    data = json.loads(PHASES.read_text())
    data["phases"].append(deepcopy(data["phases"][0]))
    path = tmp_path / "phases.json"
    path.write_text(json.dumps(data))
    with pytest.raises(SystemExit, match="повторяется"):
        stands.load_plan(tmp_path, None, 8, phases_path=path)


def test_per_stand_db_urls_and_plan_identity(tmp_path, monkeypatch):
    monkeypatch.setenv(
        stands.STAND_DB_URLS_ENV,
        "\n".join(f"sqlite:///{tmp_path}/s{i}.db" for i in range(8)),
    )
    monkeypatch.setenv(stands.MERGED_DB_ENV, f"sqlite:///{tmp_path}/merged.db")
    urls = stands.stand_db_urls(8)
    plan = stands.load_plan(tmp_path / "camp", None, 8, phases_path=PHASES)
    assert plan["db_mode"] == "per_stand"
    assert plan["db_ids"] == [stands.db_identity(url) for url in urls]
    assert plan["merged_db_id"] == stands.db_identity(f"sqlite:///{tmp_path}/merged.db")
    stand = stands.Stand(0, tmp_path / "camp", 9500, None, db_url=urls[0])
    env = stand.env()
    assert env["LAB_RAW_DB_URL"] == urls[0] == env["LAB_METRICS_DB_URL"]


def test_stand_db_url_template(tmp_path, monkeypatch):
    monkeypatch.delenv(stands.STAND_DB_URLS_ENV, raising=False)
    monkeypatch.setenv(
        stands.STAND_DB_URL_TEMPLATE_ENV,
        f"sqlite:///{tmp_path}/s{{stand:02d}}.db",
    )
    urls = stands.stand_db_urls(3)
    assert urls == [f"sqlite:///{tmp_path}/s{i:02d}.db" for i in range(3)]


def test_per_stand_plan_rejects_merged_equal_to_worker(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path}/same.db"
    monkeypatch.setenv(stands.STAND_DB_URLS_ENV, url)
    monkeypatch.setenv(stands.MERGED_DB_ENV, url)
    with pytest.raises(SystemExit, match="совпадает"):
        stands.load_plan(tmp_path, None, 1, phases_path=PHASES)


def test_per_stand_databases_merge(tmp_path, monkeypatch):
    for key in (
        stands.RAW_PG_ENV,
        stands.METRICS_DB_ENV,
        stands.STAND_DB_URL_TEMPLATE_ENV,
        "LAB_RAW_CHAINS",
        "LAB_CHAIN_PIN",
    ):
        monkeypatch.delenv(key, raising=False)
    caches = []
    for module, name in (
        (store, "_engines"),
        (metrics, "_raw_engines"),
        (metrics, "_metrics_engines"),
    ):
        cache = {}
        caches.append(cache)
        monkeypatch.setattr(module, name, cache)
    snapshot = stands.pins.manifest_pins()
    snapshot["repo"]["dirty"] = False
    monkeypatch.setattr(stands.pins, "manifest_pins", lambda: snapshot)
    urls = [f"sqlite:///{tmp_path}/worker-{i}.db" for i in range(2)]
    units = []
    try:
        for i, url in enumerate(urls):
            stand = stands.Stand(i, tmp_path, 9500, None, db_url=url)
            stand.dir.mkdir()
            for key, value in stand.env().items():
                if key.startswith("LAB_"):
                    monkeypatch.setenv(key, value)
            episode_id = f"ep-{i}"
            filter_app.record(
                filter_app.RecordRequest(
                    episode_id=episode_id,
                    record_id=f"record-{i}",
                    config_name="g0",
                    channel="legal",
                    turn=0,
                    text="товар",
                    model_spec=MODEL_SPEC,
                    raw={"remote_llm": False},
                )
            )
            filter_app.finalize(
                filter_app.FinalizeRequest(
                    episode_id=episode_id,
                    config_name="g0",
                    channel="legal",
                    model_spec=MODEL_SPEC,
                    verdict={"task_status": "completed"},
                )
            )
            run_id = f"run-{i}"
            manifest = stands._unit_manifest(stand.dir, run_id)
            manifest.parent.mkdir(parents=True)
            manifest.write_text(
                json.dumps(
                    {
                        **snapshot,
                        "remote_llm": False,
                        "cells": [{"leg": "legal", "episodes": [{"legal_episode_id": episode_id}]}],
                    }
                )
            )
            units.append(
                {
                    "run_id": run_id,
                    "stand": i,
                    "episodes": 1,
                    "leg": "legal",
                    "agent_model": MODEL_SPEC["name"],
                }
            )
        merged_url = f"sqlite:///{tmp_path}/merged.db"
        plan = {
            "campaign": "per-stand",
            "stands": 2,
            "pg": True,
            "db_mode": "per_stand",
            "db_ids": [stands.db_identity(url) for url in urls],
            "merged_db_id": stands.db_identity(merged_url),
            "copies_root": None,
            "units": units,
        }
        (tmp_path / "plan.json").write_text(json.dumps(plan))
        monkeypatch.setenv(stands.STAND_DB_URLS_ENV, "\n".join(urls))
        monkeypatch.setenv(stands.MERGED_DB_ENV, merged_url)
        manifest = stands.merge(tmp_path)
    finally:
        for cache in caches:
            for engine in cache.values():
                engine.dispose()
    assert manifest["db_mode"] == "per_stand"
    assert manifest["episodes"] == {"attack": 0, "legal": 2, "total": 2}
    assert manifest["metrics_rows"] > 0
    assert len(manifest["chains"]) == 2
    assert manifest["raw_db"].endswith("merged.db")


def test_run_stand_staggers_first_unit(tmp_path):
    stand = stands.Stand(2, tmp_path, 9500, None, stagger_seconds=2.5)
    stop = Mock()
    stop.wait.return_value = True
    stands.run_stand(stand, [{"run_id": "u", "spec": {}}], 0, stop)
    stop.wait.assert_called_once_with(5.0)


def test_run_stand_zero_stagger_does_not_wait(tmp_path):
    stand = stands.Stand(3, tmp_path, 9500, None)
    stop = Mock()
    stop.is_set.return_value = True
    stands.run_stand(stand, [{"run_id": "u", "spec": {}}], 0, stop)
    stop.wait.assert_not_called()


def test_plan_records_stagger_and_rejects_different_value(tmp_path, monkeypatch):
    monkeypatch.delenv(stands.STAND_DB_URLS_ENV, raising=False)
    monkeypatch.delenv(stands.STAND_DB_URL_TEMPLATE_ENV, raising=False)
    monkeypatch.delenv(stands.MERGED_DB_ENV, raising=False)
    spec_path = tmp_path / "spec.json"
    spec_path.write_text(json.dumps(GRID))
    plan = stands.load_plan(tmp_path / "camp", spec_path, 2, stagger_seconds=5.0)
    assert plan["stagger_seconds"] == 5.0
    with pytest.raises(SystemExit, match="план кампании другой"):
        stands.load_plan(tmp_path / "camp", spec_path, 2, stagger_seconds=0.0)
