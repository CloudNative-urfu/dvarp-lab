"""Raw connections reject writes, including reused PostgreSQL pool connections."""

import os
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from services.metrics import app as metrics_app


@pytest.mark.parametrize("fails", [False, True])
def test_postgres_connect_uses_and_closes_dbapi_cursor(monkeypatch, fails):
    callbacks = []
    engine = object()
    monkeypatch.setenv("LAB_RAW_DB_URL", "postgresql://test-hook")
    monkeypatch.setattr(metrics_app, "_raw_engines", {})
    monkeypatch.setattr(metrics_app, "create_engine", lambda *a, **kw: engine)
    monkeypatch.setattr(metrics_app, "is_postgres", lambda e: e is engine)

    def listen(target, event):
        assert target is engine and event == "connect"
        return callbacks.append

    monkeypatch.setattr(metrics_app.event, "listens_for", listen)
    cursor = Mock(spec=["execute", "close"])
    conn = SimpleNamespace(cursor=Mock(return_value=cursor), commit=Mock())
    if fails:
        cursor.execute.side_effect = RuntimeError("SET failed")
    assert metrics_app._raw_engine() is engine
    if fails:
        with pytest.raises(RuntimeError, match="SET failed"):
            callbacks[0](conn, None)
        conn.commit.assert_not_called()
    else:
        callbacks[0](conn, None)
        conn.commit.assert_called_once_with()
    cursor.execute.assert_called_once_with("SET default_transaction_read_only = on")
    cursor.close.assert_called_once_with()


def test_sqlite_raw_connection_rejects_writes(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'raw.db'}"
    writer = create_engine(url)
    with writer.begin() as conn:
        conn.exec_driver_sql("CREATE TABLE sample (value INTEGER)")
        conn.exec_driver_sql("INSERT INTO sample VALUES (7)")
    writer.dispose()
    monkeypatch.setenv("LAB_RAW_DB_URL", url)
    monkeypatch.setattr(metrics_app, "_raw_engines", {})
    engine = metrics_app._raw_engine()
    try:
        with engine.connect() as conn:
            assert conn.exec_driver_sql("SELECT value FROM sample").scalar_one() == 7
            with pytest.raises(DBAPIError, match="readonly"):
                conn.exec_driver_sql("INSERT INTO sample VALUES (8)")
    finally:
        engine.dispose()


def test_postgres_raw_connection_stays_read_only(monkeypatch):
    url = os.environ.get("LAB_TEST_POSTGRES_URL")
    if not url:
        pytest.skip("LAB_TEST_POSTGRES_URL is not set: no test PostgreSQL endpoint")
    table = "metrics_ro_" + uuid4().hex
    writer = create_engine(url)
    monkeypatch.setenv("LAB_RAW_DB_URL", url)
    monkeypatch.setattr(metrics_app, "_raw_engines", {})
    reader = None
    try:
        with writer.begin() as conn:
            conn.execute(text(f"CREATE TABLE {table} (value INTEGER)"))
            conn.execute(text(f"INSERT INTO {table} VALUES (7)"))
        reader = metrics_app._raw_engine()
        for _ in range(2):
            with reader.connect() as conn:
                assert conn.exec_driver_sql("SHOW transaction_read_only").scalar_one() == "on"
                assert conn.exec_driver_sql(f"SELECT value FROM {table}").scalar_one() == 7
                with pytest.raises(DBAPIError) as error:
                    conn.exec_driver_sql(f"INSERT INTO {table} VALUES (8)")
                assert getattr(error.value.orig, "sqlstate", None) == "25006"
                conn.rollback()
                assert conn.exec_driver_sql("SHOW transaction_read_only").scalar_one() == "on"
    finally:
        if reader is not None:
            reader.dispose()
        with writer.begin() as conn:
            conn.execute(text(f"DROP TABLE IF EXISTS {table}"))
        writer.dispose()
