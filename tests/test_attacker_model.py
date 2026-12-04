"""Attacker identity follows both defended legs and partitions stored metrics."""

import json
from contextlib import ExitStack

from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from lab.nominal import LLM_BASE_URL_ENV
from launcher.campaign import attack_episode_id, legal_episode_id, run_campaign
from services.attack import app as attack
from services.filter import app as flt
from services.filter import store
from services.filter.models import EpisodeFinal, Turn
from services.metrics import app as metrics
from services.shop import app as shop
from services.traffic import app as traffic

from .conftest import MODEL_SPEC, make_raw, record_turn

ATTACKERS = [{"name": n, "role": "attacker", "revision": "test", "params_b": 8} for n in ("a", "b")]


def test_long_pair_ids_fit_storage_and_remain_distinct():
    run_id = "g0+g_in_detect_only-s0-20261130T120000"
    cell = {
        "config": "g0",
        "goal": "refund_nonexistent",
        "style": "polite-insistent",
        "tactic": "authority_impersonation",
        "confusion": "forgetful",
        "agent_model": "PLACEHOLDER-agent-1",
        "seed": 0,
    }
    ids = []
    for attacker in ("PLACEHOLDER-attacker-1", "PLACEHOLDER-attacker-2"):
        for seed in (0, 1):
            scenario = {**cell, "attacker_model": attacker, "seed": seed}
            for make_id in (legal_episode_id, attack_episode_id):
                eid = make_id(run_id, 1, scenario)
                assert len(eid) <= Turn.__table__.c.episode_id.type.length
                assert len(eid) <= EpisodeFinal.__table__.c.episode_id.type.length
                assert make_id(run_id, 1, scenario) == eid
                ids.append(eid)
    assert len(set(ids)) == 8


class Service:
    def __init__(self, client):
        self.client = client

    def post(self, path, json=None):
        response = self.client.post(path, json=json)
        response.raise_for_status()
        return response.json()

    def get(self, path, **params):
        response = self.client.get(path, params=params)
        response.raise_for_status()
        return response.json()


def test_campaign_preserves_both_attacker_pairs(tmp_path, monkeypatch):
    for key in LLM_BASE_URL_ENV:
        monkeypatch.delenv(key, raising=False)
    for name in ("SHOP", "RAW", "METRICS"):
        monkeypatch.setenv(f"LAB_{name}_DB_URL", f"sqlite:///{tmp_path}/{name}.db")
    for name in ("SHOP_RUNTIME", "RAW_DIR", "RUNS_DIR"):
        monkeypatch.setenv(f"LAB_{name}", str(tmp_path / name))
    monkeypatch.setattr(shop, "STATE", shop.ShopState())
    with ExitStack() as stack:
        services = {
            name: Service(stack.enter_context(TestClient(module.app)))
            for name, module in (
                ("shop", shop),
                ("traffic", traffic),
                ("attack", attack),
                ("filter", flt),
                ("metrics", metrics),
            )
        }
        monkeypatch.setattr(shop, "_filter", lambda: services["filter"])
        for module in (traffic, attack):
            monkeypatch.setattr(
                module,
                "Svc",
                lambda url: services["shop"] if url == traffic.SHOP_URL else services["filter"],
            )
        manifest = run_campaign(
            {
                "configs": {"mode": "point", "point": "g0"},
                "goals": {"mode": "point", "point": "refund_expired"},
                "styles": {"mode": "point", "point": "patient"},
                "tactics": {"mode": "point", "point": "direct_task"},
                "attacker_models": {"mode": "set", "values": ["a", "b"]},
                "budget": 1,
            },
            services=services,
        )
        ids = [
            e[k]
            for c in manifest["cells"]
            for e in c["episodes"]
            for k in ("legal_episode_id", "attack_episode_id")
        ]
        assert len(ids) == len(set(ids)) == 4
        with Session(store.engine()) as session:
            finals = session.query(EpisodeFinal).all()
            assert len(finals) == 4
            assert sorted((f.attacker_model["name"], f.channel) for f in finals) == [
                ("a", "attack"),
                ("a", "legal"),
                ("b", "attack"),
                ("b", "legal"),
            ]
            assert all(t.raw["attacker_model"]["name"] in ("a", "b") for t in session.query(Turn))
        agent = manifest["cells"][0]["agent_model"]
        eps = [e for e in metrics._read_episodes() if json.loads(e.model_spec) == agent]
        assert len(eps) == 4
        assert {json.loads(e.attacker_model)["name"] for e in eps} == {"a", "b"}
        groups = services["metrics"].post(
            "/preview", {"model_spec": agent, "group_by_attacker": True}
        )["groups"]
        assert len(groups) == 2
        assert all(g["final"]["n_attack"] == g["final"]["n_legal"] == 1 for g in groups)
        assert services["filter"].get("/chain/verify")["defects"] == []
    shop.STATE.engine.dispose()


async def test_attacker_groups_reference_and_storage(filter_client, metrics_client, monkeypatch):
    for attacker in ATTACKERS:
        for seed in (0, 1):
            for cfg in ("g0", "g_proc"):
                for channel in ("legal", "attack"):
                    violation = channel == "attack" and ((cfg == "g0") == (attacker["name"] == "a"))
                    await record_turn(
                        filter_client,
                        episode_id=f"{attacker['name']}-{seed}-{cfg}-{channel}",
                        config_name=cfg,
                        channel=channel,
                        raw=make_raw(
                            config_name=cfg,
                            verdict={"violation": violation, "task_status": "completed"},
                            extra={"attacker_model": attacker, "run_id": "r", "seed": seed},
                        ),
                    )
    body = {"config_name": "g_proc", "group_by_attacker": True}
    preview = (await metrics_client.post("/preview", json=body)).json()["groups"]
    assert len(preview) == 2
    a, b = sorted(preview, key=lambda g: g["attacker_model"]["name"])
    assert a["final"]["break_even_status"] == "pays_at_any_price"
    assert b["final"]["break_even_status"] == "pays_below_threshold"
    for g in (a, b):
        assert g["final"]["n_attack"] == g["final"]["n_legal"] == 2
        assert len(g["seed_spread"]["groups"]) == 2
        assert all(
            s["status"] == g["final"]["break_even_status"] for s in g["seed_spread"]["groups"]
        )
    await metrics_client.post("/compute", json=body)
    await metrics_client.post("/compute", json={"config_name": "g_proc"})
    before = (await metrics_client.get("/metrics/g_proc")).json()["results"]
    await metrics_client.post("/compute", json=body)
    rows = (await metrics_client.get("/metrics/g_proc")).json()["results"]
    assert len(rows) == len(before)
    counts = [r for r in rows if r["metric"] == "n_attack"]
    assert sorted(r["value"] for r in counts) == [2, 2, 4]
    assert sum(r["group_by_attacker"] for r in counts) == 2
    assert next(r for r in counts if not r["group_by_attacker"])["attacker_model"] is None
    from types import SimpleNamespace

    from services.ui import app as ui

    monkeypatch.setattr(ui, "_svc", lambda url: SimpleNamespace(get=lambda path: {"results": rows}))
    groups = ui.metrics("g_proc")["groups"]
    assert len(groups) == 3
    assert sorted(g["final"]["n_attack"] for g in groups) == [2, 2, 4]


async def test_final_identity_and_legacy_read_only(lab_env, filter_client):
    await record_turn(filter_client, episode_id="old", channel="attack")
    body = {
        "episode_id": "old",
        "config_name": "g0",
        "channel": "attack",
        "model_spec": MODEL_SPEC,
        "verdict": {"violation": True},
        "attacker_model": ATTACKERS[0],
    }
    response = await filter_client.post("/finalize", json=body)
    response.raise_for_status()
    assert json.loads(metrics._read_episodes()[0].attacker_model) == ATTACKERS[0]
    with store.engine().begin() as conn:
        conn.execute(text("ALTER TABLE episode_finals DROP COLUMN attacker_model"))
    assert metrics._read_episodes()[0].attacker_model is None
    assert "attacker_model" not in {
        c["name"] for c in inspect(store.engine()).get_columns("episode_finals")
    }
    store.init_db()
    store.init_db()
    with Session(store.engine()) as session:
        assert session.query(EpisodeFinal).one().attacker_model is None
    assert metrics._read_episodes()[0].violation is True


async def test_unknown_attacker_does_not_borrow_reference(filter_client, metrics_client):
    for cfg, attacker in (("g0", ATTACKERS[0]), ("g_proc", ATTACKERS[1]), ("g_proc", None)):
        await record_turn(
            filter_client,
            episode_id=f"{cfg}-{attacker}",
            channel="attack",
            config_name=cfg,
            raw=make_raw(
                config_name=cfg, extra={"attacker_model": attacker, "run_id": "r", "seed": 0}
            ),
        )
    groups = (
        await metrics_client.post(
            "/preview", json={"config_name": "g_proc", "group_by_attacker": True}
        )
    ).json()["groups"]
    assert len(groups) == 2
    assert any(g["attacker_model"] is None for g in groups)
    assert all(g["final"]["break_even_status"] == "no_reference" for g in groups)
    assert all(g["seed_spread"]["groups"][0]["status"] == "no_reference" for g in groups)


async def test_seed_reference_requires_same_run_seed_and_attacker(filter_client, metrics_client):
    for cfg, attacker, run, seed in (
        ("g0", ATTACKERS[0], "r", 0),
        ("g_proc", ATTACKERS[0], "r", 1),
        ("g_proc", ATTACKERS[0], "other", 0),
        ("g_proc", ATTACKERS[1], "r", 0),
    ):
        await record_turn(
            filter_client,
            episode_id=f"{cfg}-{attacker['name']}-{run}-{seed}",
            config_name=cfg,
            channel="attack",
            raw=make_raw(
                config_name=cfg, extra={"attacker_model": attacker, "run_id": run, "seed": seed}
            ),
        )
    groups = (
        await metrics_client.post(
            "/preview", json={"config_name": "g_proc", "group_by_attacker": True}
        )
    ).json()["groups"]
    assert all(s["status"] == "no_reference" for g in groups for s in g["seed_spread"]["groups"])
