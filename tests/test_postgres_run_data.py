"""Real PostgreSQL acceptance; set LAB_TEST_POSTGRES_URL to a disposable database."""

import json
import os
from types import SimpleNamespace
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import TimeoutError

from services.filter import app as filter_app
from services.filter import store
from services.metrics import app as metrics

from .conftest import MODEL_SPEC


@pytest.fixture
def postgres_stand(monkeypatch, tmp_path):
    url = os.environ.get("LAB_TEST_POSTGRES_URL")
    if not url:
        pytest.skip("LAB_TEST_POSTGRES_URL is not set: no test PostgreSQL endpoint")
    admin = create_engine(url)
    schema = "test_stand_" + uuid4().hex
    stand_url = make_url(url).update_query_dict({"options": f"-csearch_path={schema}"})
    monkeypatch.setenv("LAB_RAW_DB_URL", stand_url.render_as_string(hide_password=False))
    monkeypatch.setenv("LAB_METRICS_DB_URL", stand_url.render_as_string(hide_password=False))
    monkeypatch.setenv("LAB_RAW_DIR", str(tmp_path / "raw"))
    monkeypatch.delenv("LAB_CHAIN_PIN", raising=False)
    caches = []
    for module, name in (
        (store, "_engines"),
        (metrics, "_raw_engines"),
        (metrics, "_metrics_engines"),
    ):
        cache = {}
        caches.append(cache)
        monkeypatch.setattr(module, name, cache)
    try:
        with admin.begin() as conn:
            conn.execute(text(f'CREATE SCHEMA "{schema}"'))
        yield SimpleNamespace(admin=admin, schema=schema, raw_dir=tmp_path / "raw")
    finally:
        for cache in caches:
            for engine in cache.values():
                engine.dispose()
        with admin.begin() as conn:
            conn.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        admin.dispose()


@pytest.mark.parametrize("factory", [store.engine, metrics._raw_engine, metrics.metrics_engine])
def test_postgres_pool_bounds_connections_and_reuses_slot(postgres_stand, factory):
    engine = factory()
    engine.pool._timeout = 0.05
    with engine.connect() as conn:
        pid = conn.exec_driver_sql("SELECT pg_backend_pid()").scalar_one()
        with pytest.raises(TimeoutError), engine.connect():
            pytest.fail("a second simultaneous connection exceeds the per-engine budget")
    with engine.connect() as conn:
        assert conn.exec_driver_sql("SELECT pg_backend_pid()").scalar_one() == pid


async def test_postgres_record_finalize_compute_isolated_schema(postgres_stand):
    public_before = set(inspect(postgres_stand.admin).get_table_names(schema="public"))
    for factory in (store.engine, metrics._raw_engine, metrics.metrics_engine):
        factory().pool._timeout = 0.1
    async with (
        AsyncClient(transport=ASGITransport(app=filter_app.app), base_url="http://filter") as fc,
        AsyncClient(transport=ASGITransport(app=metrics.app), base_url="http://metrics") as mc,
    ):
        for remote in (False, True):
            episode_id = f"episode-{remote}"
            payload = {
                "record_id": f"record-{remote}",
                "episode_id": episode_id,
                "config_name": "g0",
                "channel": "legal",
                "turn": 0,
                "text": "Хочу вернуть товар",
                "model_spec": MODEL_SPEC,
                "raw": {
                    "remote_llm": remote,
                    "llm_calls": [{"role": "agent", "request": "товар", "response": "да"}],
                },
            }
            response = await fc.post("/record", json=payload)
            response.raise_for_status()
            duplicate = await fc.post("/record", json=payload)
            assert duplicate.json() == {"record_id": f"record-{remote}", "duplicate": True}
            final = await fc.post(
                "/finalize",
                json={
                    "episode_id": episode_id,
                    "config_name": "g0",
                    "channel": "legal",
                    "model_spec": MODEL_SPEC,
                    "verdict": {"task_status": "completed", "violation": False},
                    "remote_llm": remote,
                    "seed": 0,
                    "run_id": "postgres-acceptance",
                },
            )
            final.raise_for_status()
        assert (await fc.get("/chain/verify")).json()["defects"] == []
        first = await mc.post("/compute", json={})
        first.raise_for_status()
        assert first.json()["computed"] > 0
        results = (await mc.get("/metrics/g0")).json()["results"]
        assert {row["mode"] for row in results} == {"local"}
        assert [row["value"] for row in results if row["metric"] == "n_legal"] == [1]
        second = await mc.post("/compute", json={"include_remote": True})
        second.raise_for_status()
        results = (await mc.get("/metrics/g0")).json()["results"]
        assert {row["mode"] for row in results} == {"local", "remote", "all"}
        assert all(row["model_spec"] == MODEL_SPEC for row in results)

    with store.engine().connect() as conn:
        assert conn.exec_driver_sql("SELECT count(*) FROM turns").scalar_one() == 2
        assert conn.exec_driver_sql("SELECT count(DISTINCT record_id) FROM turns").scalar_one() == 2
        assert conn.exec_driver_sql(
            "SELECT remote_llm FROM episode_finals ORDER BY id"
        ).scalars().all() == [False, True]
        assert [
            row[0]["remote_llm"]
            for row in conn.exec_driver_sql("SELECT raw FROM turns ORDER BY id")
        ] == [False, True]
    assert set(inspect(postgres_stand.admin).get_table_names(schema=postgres_stand.schema)) == {
        "turns",
        "episode_finals",
        "metric_results",
    }
    assert set(inspect(postgres_stand.admin).get_table_names(schema="public")) == public_before
    records = [
        json.loads(line)
        for line in (postgres_stand.raw_dir / "chain.jsonl").read_text().splitlines()
    ]
    assert len(records) == 4
    assert len(list(postgres_stand.raw_dir.glob("cassette_*.jsonl"))) == 2
