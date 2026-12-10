"""Backup must not archive data before a complete, verified restore."""

import json
import os
import shutil
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Connection, make_url

from lab.chain import Chain
from scripts import backup_run
from scripts.backup_run import _pg, backup


@pytest.mark.parametrize("manifest", [{}, {"partial": True}, {"partial": False, "metrics_rows": 0}])
def test_backup_refuses_incomplete_merge_before_connecting(tmp_path, manifest):
    root = tmp_path / "campaign"
    (root / "merged").mkdir(parents=True)
    (root / "merged" / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="завершён"):
        backup(
            root,
            tmp_path / "backup",
            "postgresql+psycopg://invalid/source",
            "postgresql+psycopg://invalid/restore",
        )
    assert not (tmp_path / "backup").exists()


@pytest.mark.parametrize("command", ["pg_dump", "pg_restore"])
def test_pg_tools_use_exact_endpoint_without_password_in_arguments(monkeypatch, command):
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs["env"]))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr("scripts.backup_run.subprocess.run", run)
    _pg([command, "--verbose"], "postgresql+psycopg://tester:synthetic@127.0.0.1:55152/restore")
    argv, env = calls[0]
    assert argv == [command, "--dbname", "postgresql://tester@127.0.0.1:55152/restore", "--verbose"]
    assert env["PGPASSWORD"] == "synthetic"


@pytest.fixture
def backup_databases():
    url = os.environ.get("LAB_TEST_POSTGRES_URL")
    if not url or not all(shutil.which(tool) for tool in ("pg_dump", "pg_restore")):
        pytest.skip("needs LAB_TEST_POSTGRES_URL with CREATEDB and PostgreSQL CLI tools")
    admin = create_engine(url)
    databases = ["backup_test_" + uuid4().hex for _ in range(2)]
    engines = []
    created = []
    try:
        with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            for name in databases:
                conn.exec_driver_sql(f'CREATE DATABASE "{name}"')
                created.append(name)
                engines.append(create_engine(make_url(url).set(database=name)))
        yield engines
    finally:
        for engine in engines:
            engine.dispose()
        with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            for name in created:
                conn.exec_driver_sql(f'DROP DATABASE "{name}"')
        admin.dispose()


@pytest.mark.parametrize("command", ["pg_dump", "pg_restore"])
def test_pg_tools_reject_query_password_before_start(monkeypatch, command):
    calls = []

    def run(*args, **kwargs):
        calls.append(args)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(backup_run.subprocess, "run", run)
    with pytest.raises(ValueError, match="password.*query"):
        _pg([command], "postgresql+psycopg://tester@localhost/source?password=synthetic")
    assert calls == []


@pytest.mark.parametrize("failure", [None, "restore", "corruption", "manifest", "runs", "rename"])
def test_real_dump_restore_archives_only_verified_data(
    backup_databases, tmp_path, monkeypatch, failure
):
    source, restored = backup_databases
    payload = {"text": "возврат", "model_spec": {"name": "fixture"}, "remote_llm": False}
    with source.begin() as conn:
        conn.exec_driver_sql("CREATE SCHEMA stand_00")
        for schema in ("public", "stand_00"):
            for table in ("turns", "episode_finals", "metric_results"):
                conn.exec_driver_sql(
                    f"CREATE TABLE {schema}.{table} (id INTEGER PRIMARY KEY, payload JSON NOT NULL)"
                )
                conn.execute(
                    text(f"INSERT INTO {schema}.{table} VALUES (1, CAST(:payload AS JSON))"),
                    {"payload": json.dumps(payload)},
                )
    root = tmp_path / "campaign"
    (root / "merged").mkdir(parents=True)
    raw = root / "stand_00" / "raw"
    raw.mkdir(parents=True)
    chain = Chain(raw / "chain.jsonl")
    chain.append(payload)
    (raw / "cassette_fixture.jsonl").write_text(json.dumps(payload) + "\n")
    run = root / "stand_00" / "runs" / "fixture"
    run.mkdir(parents=True)
    (run / "manifest.json").write_text('{"run_id":"fixture"}')
    (root / "plan.json").write_text('{"stands":1,"units":[{"stand":0,"run_id":"fixture"}]}')
    if failure == "manifest":
        (run / "manifest.json").unlink()
    elif failure == "runs":
        shutil.rmtree(run.parent)
    url = source.url.render_as_string(hide_password=False)
    restore_url = restored.url.render_as_string(hide_password=False)
    manifest = {
        "partial": False,
        "metrics_rows": 1,
        "raw_db": url,
        "metrics_db": url,
        "turns": 1,
        "episodes": {"total": 1},
        "chains": [{"stand": "stand_00", "path": str(chain.path), "head": chain.head()}],
    }
    renamed = []
    if failure == "rename":
        with source.begin() as conn:
            conn.exec_driver_sql("CREATE SCHEMA stand_01")
            for table in ("turns", "episode_finals", "metric_results"):
                conn.exec_driver_sql(f"CREATE TABLE stand_01.{table} AS TABLE stand_00.{table}")
        shutil.copytree(root / "stand_00", root / "stand_01")
        manifest["chains"].append(
            {
                "stand": "stand_01",
                "path": str(root / "stand_01/raw/chain.jsonl"),
                "head": chain.head(),
            }
        )
        (root / "plan.json").write_text(
            json.dumps(
                {"stands": 2, "units": [{"stand": i, "run_id": "fixture"} for i in range(2)]}
            )
        )
        original_sql = Connection.exec_driver_sql

        def exec_sql(conn, statement, *args, **kwargs):
            if statement.startswith("ALTER SCHEMA"):
                if renamed:
                    raise RuntimeError("injected second rename failure")
                result = original_sql(conn, statement, *args, **kwargs)
                renamed.append(statement)
                return result
            return original_sql(conn, statement, *args, **kwargs)

        monkeypatch.setattr(Connection, "exec_driver_sql", exec_sql)
    (root / "merged" / "manifest.json").write_text(json.dumps(manifest))
    original_pg = backup_run._pg

    def run_pg(command, endpoint):
        if command[0] == "pg_restore" and failure == "restore":
            raise RuntimeError("injected restore failure")
        original_pg(command, endpoint)
        if command[0] == "pg_restore" and failure == "corruption":
            with restored.begin() as conn:
                conn.exec_driver_sql("UPDATE public.turns SET payload = '{}'::json")

    monkeypatch.setattr(backup_run, "_pg", run_pg)
    destination = tmp_path / "backup"
    if failure:
        with pytest.raises((ValueError, RuntimeError), match="failure|расходится|manifest"):
            backup(root, destination, url, restore_url)
        assert "stand_00" in inspect(source).get_schema_names()
        if failure == "rename":
            schemas = inspect(source).get_schema_names()
            assert len(renamed) == 1
            assert "stand_01" in schemas
            assert not any(name.startswith("archive_") for name in schemas)
        if (destination / "backup.json").exists():
            assert not json.loads((destination / "backup.json").read_text())["verified"]
        else:
            assert not destination.exists()
    else:
        report = backup(root, destination, url, restore_url)
        assert report["verified"] is True
        archived = report["archived_schemas"]["stand_00"]
        schemas = set(inspect(source).get_schema_names())
        assert "stand_00" not in schemas and {"public", archived} <= schemas
        for engine, schema in (
            (source, archived),
            (source, "public"),
            (restored, "stand_00"),
            (restored, "public"),
        ):
            with engine.connect() as conn:
                assert (
                    conn.exec_driver_sql(f'SELECT payload FROM "{schema}".turns').scalar_one()
                    == payload
                )
        assert (destination / "run-data.dump").stat().st_size > 0
        copied = json.loads((destination / "campaign" / "merged" / "manifest.json").read_text())
        shutil.rmtree(root)
        assert Chain(copied["chains"][0]["path"]).verify() == []
        assert (
            destination / "campaign" / "stand_00" / "runs" / "fixture" / "manifest.json"
        ).exists()
