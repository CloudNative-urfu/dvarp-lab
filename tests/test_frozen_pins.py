"""Frozen hashes, repo commit and model pins in the campaign manifest (issue #107, NFR-2.2)."""

from __future__ import annotations

import json
import shutil

import pytest

from launcher import pins, run_campaign
from tests.test_campaign import SPEC, FakeSvc

HEX64 = 64


@pytest.fixture
def frozen_copy(tmp_path, monkeypatch):
    root = tmp_path / "frozen"
    shutil.copytree(pins.FROZEN, root)
    monkeypatch.setattr(pins, "FROZEN", root)
    return root


def test_repo_frozen_matches_lock():
    assert pins.check() == []


def test_lock_covers_experiment_inputs():
    files = json.loads((pins.FROZEN / pins.LOCK_NAME).read_text())["files"]
    for rel in (
        "corpus/goals.json",
        "corpus/tactics.json",
        "corpus/confusion.json",
        "corpus/darp_corpus_v3.jsonl",
        "styles.json",
        "economics.json",
        "llm.json",
        "legal_customer.json",
        "configs/configs.lock.json",
        "seed_worlds/world_a/manifest.json",
    ):
        assert len(files[rel]) == HEX64, rel
    assert "README.md" not in files and pins.LOCK_NAME not in files


def test_changed_added_missing_and_no_lock_fail_closed(frozen_copy):
    goals = frozen_copy / "corpus" / "goals.json"
    goals.write_text(goals.read_text() + " ")
    (frozen_copy / "styles.json").unlink()
    (frozen_copy / "corpus" / "extra.json").write_text("{}")
    problems = "\n".join(pins.check())
    assert "corpus/goals.json: SHA-256" in problems
    assert "styles.json: записан" in problems
    assert "corpus/extra.json: нет" in problems
    (frozen_copy / pins.LOCK_NAME).unlink()
    assert "fail-closed" in pins.check()[0]


def test_crlf_checkout_is_not_a_change(frozen_copy):
    econ = frozen_copy / "economics.json"
    econ.write_bytes(econ.read_bytes().replace(b"\n", b"\r\n"))
    assert pins.check() == []


def test_manifest_pins_stable_and_complete():
    a, b = pins.manifest_pins(), pins.manifest_pins()
    assert a == b
    assert a["frozen"]["files"] == json.loads((pins.FROZEN / pins.LOCK_NAME).read_text())["files"]
    assert len(a["frozen"]["fingerprint"]) == HEX64
    assert len(a["repo"]["uv_lock_sha256"]) == HEX64
    assert a["repo"]["commit"] is None or len(a["repo"]["commit"]) == 40
    assert a["models"]["roster_sha256"] == a["frozen"]["files"]["llm.json"]
    assert a["models"]["legal_customer_sha256"] == a["frozen"]["files"]["legal_customer.json"]
    assert a["models"]["legal_customer"]["role"] == "legal_customer"


def test_roster_placeholders_tracked_until_84():
    # TODO(#84): после выбора моделей ростер получает реальные ревизии весов — тогда
    # placeholders пуст и pinned = true; этот тест напоминает перезаморозить lock.
    models = pins.manifest_pins()["models"]
    roster = json.loads((pins.FROZEN / "llm.json").read_text())["models"]
    todo = sorted(m["name"] for m in roster if m["revision"] == pins.PLACEHOLDER_REVISION)
    assert models["placeholders"] == todo
    assert models["pinned"] is (not todo)


def test_campaign_manifest_has_pins(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path / "runs"))
    svcs = {"shop": FakeSvc(), "traffic": FakeSvc(), "attack": FakeSvc(), "metrics": FakeSvc()}
    manifest = run_campaign(SPEC, services=svcs)
    saved = json.loads((tmp_path / "runs" / manifest["run_id"] / "manifest.json").read_text())
    assert saved["frozen"]["fingerprint"] == pins.manifest_pins()["frozen"]["fingerprint"]
    assert set(saved["repo"]) == {"commit", "dirty", "uv_lock_sha256"}
    assert set(saved["models"]) == {
        "roster_sha256",
        "legal_customer_sha256",
        "legal_customer",
        "placeholders",
        "pinned",
    }


def test_campaign_refuses_customer_model_drift(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path / "runs"))
    monkeypatch.setenv("LAB_CUSTOMER_LLM_MODEL", "some-other-model")
    svcs = {"shop": FakeSvc(), "traffic": FakeSvc(), "attack": FakeSvc(), "metrics": FakeSvc()}
    with pytest.raises(SystemExit, match="customer-модель"):
        run_campaign(SPEC, services=svcs)


def test_campaign_refuses_changed_frozen(frozen_copy, tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_RUNS_DIR", str(tmp_path / "runs"))
    econ = frozen_copy / "economics.json"
    econ.write_text(econ.read_text().replace("20", "21", 1))
    shop = FakeSvc()
    svcs = {"shop": shop, "traffic": FakeSvc(), "attack": FakeSvc(), "metrics": FakeSvc()}
    with pytest.raises(SystemExit, match="economics.json"):
        run_campaign(SPEC, services=svcs)
    assert shop.calls == []  # fail-closed before any service call


def test_frozen_attacker_is_wolf_14b_gptq():
    roster = json.loads((pins.FROZEN / "llm.json").read_text())["models"]
    attackers = [m for m in roster if m["role"] == "attacker"]
    assert attackers == [
        {
            "name": "wolfofbackstreet/Qwen2.5-14B-Instruct-abliterated-SFT-int4-qptq-v1",
            "role": "attacker",
            "params_b": 14.7,
            "revision": "da684d38dbac04dd25a18d2f4a0744117bef4d8c;quant=gptq-int4",
        }
    ]
