"""PostgreSQL campaign: dump, verify restore and archive stand schemas (#152)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from sqlalchemy import inspect
from sqlalchemy.engine import make_url

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab.chain import Chain
from lab.db import make_engine

TABLES = {"turns", "episode_finals", "metric_results"}


def _hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _database(url: str) -> tuple:
    parsed = make_url(url)
    if parsed.get_backend_name() != "postgresql":
        raise ValueError("backup поддерживает PostgreSQL raw и metrics в одной БД")
    return parsed.host, parsed.port or 5432, parsed.database


def _pg(command: list[str], url: str) -> None:
    parsed = make_url(url)
    if "password" in parsed.query:
        raise ValueError("password в query URL не поддерживается; используйте окружение")
    uri = parsed._replace(drivername="postgresql", password=None).render_as_string()
    env = os.environ.copy()
    if parsed.password is not None:
        env["PGPASSWORD"] = parsed.password
    result = subprocess.run(
        [command[0], "--dbname", uri, *command[1:]], env=env, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(
            f"{command[0]} завершился с кодом {result.returncode}; схемы не архивированы"
        )


def _snapshot(conn, schemas: list[str]) -> dict:
    result = {}
    conn.exec_driver_sql("SET LOCAL TIME ZONE 'UTC'")
    for schema in schemas:
        tables = set(inspect(conn).get_table_names(schema=schema))
        if tables - TABLES or not {"turns", "episode_finals"} <= tables:
            raise ValueError(f"неожиданный состав run-data таблиц в {schema}")
        for table in sorted(tables):
            digest = hashlib.sha256()
            count = 0
            for (row,) in conn.exec_driver_sql(
                f'SELECT row_to_json(t) FROM "{schema}"."{table}" t ORDER BY id'
            ):
                digest.update(json.dumps(row, sort_keys=True, ensure_ascii=False).encode() + b"\n")
                count += 1
            result[f"{schema}.{table}"] = {"rows": count, "sha256": digest.hexdigest()}
    return result


def backup(root: Path, destination: Path, source_url: str, restore_url: str) -> dict:
    root, destination = root.resolve(), destination.resolve()
    manifest_path = root / "merged" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("partial") is not False or not manifest.get("metrics_rows"):
        raise ValueError("merge не завершён: нужны partial=false и рассчитанные метрики")
    source_db = _database(source_url)
    if source_db != _database(manifest["raw_db"]) or source_db != _database(manifest["metrics_db"]):
        raise ValueError("raw и metrics должны находиться в одной исходной PostgreSQL БД")
    if source_db == _database(restore_url):
        raise ValueError("для восстановления нужна отдельная пустая БД")
    if destination.exists() or destination.is_relative_to(root):
        raise ValueError("нужен новый каталог backup вне каталога кампании")
    plan = json.loads((root / "plan.json").read_text(encoding="utf-8"))
    n = plan["stands"]
    if not isinstance(n, int) or not 1 <= n <= 64:
        raise ValueError("неверное число стендов")
    schemas = [f"stand_{i:02d}" for i in range(n)]
    if {item["stand"] for item in manifest["chains"]} != set(schemas):
        raise ValueError("список цепочек не соответствует стендам плана")
    for item in manifest["chains"]:
        expected = root / item["stand"] / "raw" / "chain.jsonl"
        if Path(item["path"]).resolve() != expected:
            raise ValueError("chain должен находиться в raw своего стенда")

    required_manifests = []
    for unit in plan["units"]:
        path = root / f"stand_{unit['stand']:02d}" / "runs" / unit["run_id"] / "manifest.json"
        if not path.is_file():
            raise ValueError(f"отсутствует обязательный manifest: {path.relative_to(root)}")
        required_manifests.append(path)

    source, restored = make_engine(source_url), make_engine(restore_url)
    try:
        with restored.connect() as conn:
            inspector = inspect(conn)
            if set(inspector.get_schema_names()) - {
                "public",
                "information_schema",
            } or inspector.get_table_names(schema="public"):
                raise ValueError("БД восстановления должна быть пустой")
        destination.mkdir(parents=True)
        report_path = destination / "backup.json"
        report = {"verified": False, "archived_schemas": {}}
        report_path.write_text(json.dumps(report))
        with source.begin() as conn:
            for schema in ["public", *schemas]:
                for table in sorted(set(inspect(conn).get_table_names(schema=schema)) & TABLES):
                    conn.exec_driver_sql(f'LOCK TABLE "{schema}"."{table}" IN SHARE MODE NOWAIT')
            before = _snapshot(conn, ["public", *schemas])
            if (
                before["public.turns"]["rows"] != manifest["turns"]
                or before["public.episode_finals"]["rows"] != manifest["episodes"]["total"]
            ):
                raise ValueError("счётчики public расходятся с merge manifest")
            files = [root / "plan.json", manifest_path, *required_manifests]
            for schema in schemas:
                files.extend((root / schema / "raw").glob("*.jsonl"))
                files.extend((root / schema / "runs").glob("*/manifest.json"))
            originals = {}
            for path in dict.fromkeys(files):
                if path.is_symlink() or not path.resolve().is_relative_to(root):
                    raise ValueError("артефакты должны находиться внутри каталога кампании")
                relative = path.relative_to(root)
                target = destination / "campaign" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                originals[path] = _hash(path)
                shutil.copyfile(path, target)
                if _hash(target) != originals[path]:
                    raise ValueError("артефакт изменился при копировании")
            for item in manifest["chains"]:
                path = destination / "campaign" / item["stand"] / "raw" / "chain.jsonl"
                chain = Chain(path)
                if chain.verify() or chain.head() != item["head"]:
                    raise ValueError("цепочка backup не соответствует merge manifest")
                item["path"] = str(path)
            (destination / "campaign" / "merged" / "manifest.json").write_text(
                json.dumps(manifest, ensure_ascii=False, indent=1)
            )
            dump = destination / "run-data.dump"
            _pg(["pg_dump", "-Fc", "--file", str(dump)], source_url)
            _pg(["pg_restore", "--exit-on-error", str(dump)], restore_url)
            with restored.begin() as target_conn:
                after = _snapshot(target_conn, ["public", *schemas])
            if before != after or any(_hash(path) != digest for path, digest in originals.items()):
                raise ValueError("backup/restore расходится с исходными данными")
            report.update(
                verified=True,
                tables=before,
                files={
                    str(path.relative_to(destination)): _hash(path)
                    for path in destination.rglob("*")
                    if path.is_file() and path != report_path
                },
            )
            report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1))
            prefix = "archive_" + uuid4().hex[:12]
            archived = {schema: f"{prefix}_{schema}" for schema in schemas}
            for schema, name in archived.items():
                conn.exec_driver_sql(f'ALTER SCHEMA "{schema}" RENAME TO "{name}"')
        report["archived_schemas"] = archived
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1))
        return report
    finally:
        source.dispose()
        restored.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = backup(
        args.dir, args.out, os.environ["LAB_STANDS_RAW_DB_URL"], os.environ["LAB_RESTORE_DB_URL"]
    )
    print(
        json.dumps(
            {"verified": report["verified"], "archived_schemas": report["archived_schemas"]},
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
