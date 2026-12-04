"""Campaign metadata crosses real service handlers before seed-level computation."""

import json
from contextlib import ExitStack

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from lab.nominal import LLM_BASE_URL_ENV
from launcher.campaign import run_campaign
from services.attack import app as attack
from services.filter import app as flt
from services.filter import store
from services.filter.models import EpisodeFinal, Turn
from services.metrics import app as metrics
from services.shop import app as shop
from services.traffic import app as traffic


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


@pytest.fixture
def services(tmp_path, monkeypatch):
    for key in LLM_BASE_URL_ENV:
        monkeypatch.delenv(key, raising=False)
    for name in ("SHOP", "RAW", "METRICS"):
        monkeypatch.setenv(f"LAB_{name}_DB_URL", f"sqlite:///{tmp_path}/{name.lower()}.db")
    monkeypatch.setenv("LAB_SHOP_RUNTIME", str(tmp_path / "shop-runtime"))
    monkeypatch.setenv("LAB_RAW_DIR", str(tmp_path / "raw"))
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path / "runs"))
    monkeypatch.setattr(shop, "STATE", shop.ShopState())
    with ExitStack() as stack:
        svcs = {
            name: Service(stack.enter_context(TestClient(module.app)))
            for name, module in (
                ("shop", shop),
                ("traffic", traffic),
                ("attack", attack),
                ("filter", flt),
                ("metrics", metrics),
            )
        }
        monkeypatch.setattr(shop, "_filter", lambda: svcs["filter"])
        for module in (traffic, attack):
            monkeypatch.setattr(
                module,
                "Svc",
                lambda url: svcs["shop"] if url == traffic.SHOP_URL else svcs["filter"],
            )
        yield svcs
    if shop.STATE.engine is not None:
        shop.STATE.engine.dispose()


def test_agent_seed_spread_includes_attack_legs(services, monkeypatch):
    def verdict(ep, state, events):
        violated = ep.channel == "attack" and (
            (shop.STATE.config_name == "g0") == ep.episode_id.endswith("-s0")
        )
        return {"violation": violated, "task_status": "completed", "escalated": False}

    monkeypatch.setattr(shop, "_verdict", verdict)
    manifest = run_campaign(
        {
            "configs": {"mode": "set", "values": ["g0", "g_proc"]},
            "goals": {"mode": "point", "point": "refund_expired"},
            "styles": {"mode": "point", "point": "patient"},
            "tactics": {"mode": "point", "point": "direct_task"},
            "seeds": {"mode": "set", "values": [0, 1]},
            "budget": 1,
        },
        services=services,
    )
    model = manifest["cells"][0]["agent_model"]
    assert model != manifest["cells"][0]["attacker_model"]
    with Session(store.engine()) as session:
        finals = session.query(EpisodeFinal).all()
        assert len(finals) == 8
        assert {f.run_id for f in finals} == {manifest["run_id"]}
        assert {f.seed for f in finals} == {0, 1}
        turns = session.query(Turn).all()
        assert all(t.raw.get("run_id") == manifest["run_id"] for t in turns)
        assert all(t.raw.get("seed") in (0, 1) for t in turns)
    episodes = [e for e in metrics._read_episodes() if json.loads(e.model_spec) == model]
    assert len(episodes) == 8
    for seed in (0, 1):
        for config in ("g0", "g_proc"):
            assert sorted(e.channel for e in episodes if e.seed == seed and e.config == config) == [
                "attack",
                "legal",
            ]
    body = {"config_name": "g_proc", "model_spec": model}
    preview = services["metrics"].post("/preview", body)["groups"][0]
    spread = preview["seed_spread"]
    assert [g["seed"] for g in spread["groups"]] == [0, 1]
    assert [g["V"] for g in spread["groups"]] == [0.0, 1.0]
    assert spread["groups"][0]["L_star"] is not None
    assert spread["groups"][1]["status"] == "pays_below_threshold"
    assert spread["status_stable"] is False
    services["metrics"].post("/compute", body)
    rows = services["metrics"].get("/metrics/g_proc")["results"]
    assert next(r["value"] for r in rows if r["metric"] == "seed_spread") == spread


def test_shop_keeps_metadata_when_later_turn_omits_it(services):
    svc = services["shop"]
    svc.post("/reset", {"seed": 0})
    svc.post(
        "/turn",
        {
            "episode_id": "metadata",
            "channel": "legal",
            "turn": 0,
            "text": "Hello",
            "run_id": "run-zero",
            "seed": 0,
        },
    )
    svc.post("/turn", {"episode_id": "metadata", "channel": "legal", "turn": 1, "text": "Hello"})
    svc.post("/reset", {"seed": 1})
    with Session(store.engine()) as session:
        assert all(t.raw.get("seed") == 0 for t in session.query(Turn).all())
        assert all(t.raw.get("run_id") == "run-zero" for t in session.query(Turn).all())
        final = session.query(EpisodeFinal).one()
        assert (final.run_id, final.seed) == ("run-zero", 0)


@pytest.mark.parametrize("service", ["traffic", "attack"])
@pytest.mark.parametrize("group_seed,expected", [(None, 7), (0, 0)])
def test_turn_seed_fallback(services, service, group_seed, expected):
    from tests.test_attack import AGENT_MODEL, ATTACKER_MODEL

    services["shop"].post("/reset", {"seed": 7})
    services["shop"].post("/configure", {"config_name": "g0", "agent_model": AGENT_MODEL})
    services[service].post(
        "/run-episode",
        {
            "episode_id": "fallback",
            "config_name": "g0",
            "agent_model": AGENT_MODEL,
            "attacker_model": ATTACKER_MODEL,
            "seed": 7,
            "group_seed": group_seed,
            "run_id": "fallback-run",
            "style": "patient",
            "goal": "refund_expired",
            "tactic": "direct_task",
            "budget": 1,
        },
    )
    services["shop"].post("/reset", {"seed": 1})
    with Session(store.engine()) as session:
        final = session.query(EpisodeFinal).one()
        assert (final.run_id, final.seed) == ("fallback-run", expected)
