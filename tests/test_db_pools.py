"""Run-data engines must bound concurrent database connections."""

from lab.db import make_engine


def test_sqlite_factory_still_executes_queries():
    engine = make_engine("sqlite://")
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("CREATE TABLE sample (value INTEGER)")
            conn.exec_driver_sql("INSERT INTO sample VALUES (7)")
        with engine.connect() as conn:
            assert conn.exec_driver_sql("SELECT value FROM sample").scalar_one() == 7
    finally:
        engine.dispose()
