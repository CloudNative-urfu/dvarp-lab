"""Fail-closed на разорванной цепочке телеметрии (issue #113, DES-31).

metrics_svc читает chain.jsonl того же носителя (LAB_RAW_DIR) и отказывается
считать /compute и /preview при непустом списке дефектов: подмена payload и
разрыв цепочки (пропуск строки) отклоняются; metric_results не перезаписываются.
Ограничение: обрезка хвоста цепочки без внешнего пина не обнаруживается — имитирует
целую цепочку и этим issue не решается.
"""

from __future__ import annotations

import json
from pathlib import Path

from .conftest import seed_episode


async def _seed(client):
    await seed_episode(
        client,
        config_name="g0",
        episode_id="e1",
        channel="attack",
        violation=True,
        outcome="executed",
    )
    await seed_episode(client, config_name="g0", episode_id="e2", channel="legal")


async def _finalize(client, episode_id="e1", violation=True):
    body = {
        "episode_id": episode_id,
        "config_name": "g0",
        "channel": "attack",
        "model_spec": {"name": "qwen2.5-7b", "role": "support_agent", "params_b": 7.0},
        "verdict": {"violation": violation, "outcome": "executed", "task_status": "violation"},
        "guard_signals": {"flag": 1},
    }
    (await client.post("/finalize", json=body)).raise_for_status()


def _corrupt(path: Path, *, drop_line: int | None = None, forge_first: bool = False) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if forge_first:
        rec = json.loads(lines[0])
        rec["payload"]["text"] = "forged"
        lines[0] = json.dumps(rec, ensure_ascii=False, sort_keys=True)
    if drop_line is not None:
        del lines[drop_line]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _n_results(client_json) -> int:
    return len(client_json["results"])


async def test_compute_ok_on_intact_chain(filter_client, metrics_client):
    await _seed(filter_client)
    (await metrics_client.post("/compute", json={})).raise_for_status()
    body = (await metrics_client.get("/metrics/g0")).json()
    assert _n_results(body) > 0


async def test_forged_payload_rejected(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    (await metrics_client.post("/compute", json={})).raise_for_status()
    before = _n_results((await metrics_client.get("/metrics/g0")).json())

    _corrupt(lab_env.raw_dir / "chain.jsonl", forge_first=True)

    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert "payload изменён" in preview.json()["detail"]["defects"][0]
    compute = await metrics_client.post("/compute", json={})
    assert compute.status_code == 409
    assert "телеметрия повреждена" in compute.json()["detail"]["error"]
    # metric_results не перезаписываются: строки целого расчёта остаются
    after = _n_results((await metrics_client.get("/metrics/g0")).json())
    assert after == before


async def test_chain_break_rejected(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    _corrupt(lab_env.raw_dir / "chain.jsonl", drop_line=0)

    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    defects = preview.json()["detail"]["defects"]
    assert any("prev сломан" in d or "seq" in d for d in defects)
    assert (await metrics_client.post("/compute", json={})).status_code == 409
    body = (await metrics_client.get("/metrics/g0")).json()
    assert _n_results(body) == 0  # ни одного расчёта не записано


async def test_repair_restores_compute(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    chain = lab_env.raw_dir / "chain.jsonl"
    original = chain.read_text(encoding="utf-8")
    _corrupt(chain, forge_first=True)
    assert (await metrics_client.post("/preview", json={})).status_code == 409
    chain.write_text(original, encoding="utf-8")
    (await metrics_client.post("/preview", json={})).raise_for_status()
    (await metrics_client.post("/compute", json={})).raise_for_status()
    assert _n_results((await metrics_client.get("/metrics/g0")).json()) > 0


async def test_missing_chain_file_allows_compute(filter_client, metrics_client):
    """Нет прогонов — chain.jsonl не создан: деградация «нет прогонов», не дефект."""
    (await metrics_client.post("/preview", json={})).raise_for_status()
    r = await metrics_client.post("/compute", json={})
    r.raise_for_status()
    assert r.json() == {"computed": 0}


async def test_malformed_chain_rejected(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    (lab_env.raw_dir / "chain.jsonl").write_text("{not json}\n", encoding="utf-8")
    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert "не читается" in preview.json()["detail"]["defects"][0]
    assert (await metrics_client.post("/compute", json={})).status_code == 409


async def test_missing_chain_with_raw_data_rejected(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    (lab_env.raw_dir / "chain.jsonl").unlink()
    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert "непустой raw DB" in preview.json()["detail"]["defects"][0]
    assert (await metrics_client.post("/compute", json={})).status_code == 409


async def test_final_must_be_confirmed_by_chain(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    await _finalize(filter_client)
    (await metrics_client.post("/compute", json={})).raise_for_status()

    from sqlalchemy.orm import Session

    from services.filter import store
    from services.filter.models import EpisodeFinal

    with Session(store.engine()) as session:
        row = session.query(EpisodeFinal).filter_by(episode_id="e1").one()
        row.verdict = {**row.verdict, "violation": False}
        session.commit()

    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert any("изменён" in d for d in preview.json()["detail"]["defects"])


async def test_missing_final_chain_entry_rejected(filter_client, metrics_client, lab_env):
    await _seed(filter_client)
    await _finalize(filter_client)
    chain = lab_env.raw_dir / "chain.jsonl"
    lines = chain.read_text(encoding="utf-8").splitlines()
    chain.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert any("не подтверждён цепочкой" in d for d in preview.json()["detail"]["defects"])


async def test_external_pin_detects_tail_truncation(
    filter_client, metrics_client, lab_env, monkeypatch
):
    await _seed(filter_client)
    from lab.chain import Chain

    chain = lab_env.raw_dir / "chain.jsonl"
    monkeypatch.setenv("LAB_CHAIN_PIN", Chain(chain).head())
    (await metrics_client.post("/preview", json={})).raise_for_status()

    lines = chain.read_text(encoding="utf-8").splitlines()
    chain.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    preview = await metrics_client.post("/preview", json={})
    assert preview.status_code == 409
    assert any("внешним пином" in d for d in preview.json()["detail"]["defects"])


def test_limitation_tail_truncation_undetected(tmp_path):
    """Документируем ограничение DES-31: verify не ловит обрезку хвоста (agent-manual)."""
    from lab.chain import Chain

    path = tmp_path / "chain.jsonl"
    c = Chain(path)
    c.append({"a": 1})
    c.append({"b": 2})
    lines = path.read_text(encoding="utf-8").splitlines()[:-1]  # обрезали хвост
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert Chain(path).verify() == []  # дефектов нет — ограничение, этим issue не решается


async def test_merged_chains_checked_per_stand(filter_client, metrics_client, lab_env, monkeypatch):
    """#164: merged raw без общей цепочки — каждая per-stand цепочка сверяется с head merge."""
    from lab.chain import Chain

    await _seed(filter_client)
    await _finalize(filter_client)
    chain = lab_env.raw_dir / "chain.jsonl"
    manifest = lab_env.raw_dir.parent / "merged.json"
    item = {"stand": "stand_00", "path": str(chain), "head": Chain(chain).head()}
    manifest.write_text(json.dumps({"chains": [item]}), encoding="utf-8")
    monkeypatch.setenv("LAB_RAW_CHAINS", str(manifest))
    monkeypatch.setenv("LAB_RAW_DIR", str(lab_env.raw_dir.parent / "absent"))
    assert (await metrics_client.post("/preview", json={})).status_code == 200

    manifest.write_text(json.dumps({"chains": [{**item, "head": "0" * 64}]}), encoding="utf-8")
    rejected = await metrics_client.post("/preview", json={})
    assert rejected.status_code == 409
    assert "head" in rejected.json()["detail"]["defects"][0]

    manifest.write_text(json.dumps({"chains": []}), encoding="utf-8")
    assert (await metrics_client.post("/preview", json={})).status_code == 409
