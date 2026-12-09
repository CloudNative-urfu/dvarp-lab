"""Пины воспроизводимости кампании (NFR-2.2, NFR-2.10; issue #107).

Якорь доверия замороженных входов — `frozen/frozen.lock.json`: SHA-256 каждого файла
`frozen/` (корпус, цели, тактики, confusion, стили, экономика, ростер, мир, конфигурации и
их lock), README не входят. Хеш считается как в shop (`repro.sha256_file`: CRLF→LF).
Кампания стартует только при совпадении с lock (fail-closed, как lock конфигураций);
осознанная перезаморозка — `uv run python -c "from launcher import pins; pins.write_lock()"`
в коммите с issue.

Манифест кампании получает блоки `frozen` (хеши файлов и общий fingerprint),
`repo` (коммит, незакоммиченные правки, SHA-256 `uv.lock`) и `models` (пин ростера).
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from lab.modelspec import load_legal_customer, load_roster
from services.shop.repro import file_hashes, hash_obj, sha256_file

REPO = Path(__file__).resolve().parents[1]
FROZEN = REPO / "frozen"
LOCK_NAME = "frozen.lock.json"
LOCK_SCHEMA = "darp-frozen-lock-1"
# PLACEHOLDER_REVISION резервирует будущие незаполненные пины: при такой ревизии
# манифест выставляет models.pinned = false. Текущий ростер уже содержит реальные
# агент-модели и атакующего с HF commit hash; замена модели требует перезаморозки lock.
PLACEHOLDER_REVISION = "TODO-#84"


def frozen_hashes(root: Path | None = None) -> dict[str, str]:
    """{относительный путь: sha256} всех файлов frozen/, кроме README и самого lock."""
    root = root or FROZEN
    return {
        rel: digest
        for rel, digest in file_hashes(root).items()
        if Path(rel).name not in ("README.md", LOCK_NAME)
    }


def check(root: Path | None = None) -> list[str]:
    """Расхождения frozen/ с lock; пустой список — замороженные входы целы."""
    root = root or FROZEN
    try:
        lock = json.loads((root / LOCK_NAME).read_text(encoding="utf-8"))
    except (FileNotFoundError, UnicodeDecodeError, json.JSONDecodeError):
        lock = None
    if not isinstance(lock, dict) or lock.get("schema") != LOCK_SCHEMA:
        return [f"{LOCK_NAME} отсутствует или повреждён — frozen/ не сверен (fail-closed)"]
    expected, actual = lock.get("files") or {}, frozen_hashes(root)
    problems = [
        f"{rel}: SHA-256 расходится с {LOCK_NAME} (изменён после заморозки)"
        for rel in sorted(expected.keys() & actual.keys())
        if expected[rel] != actual[rel]
    ]
    problems += [
        f"{rel}: нет в {LOCK_NAME} (добавлен после заморозки)"
        for rel in sorted(actual.keys() - expected.keys())
    ]
    problems += [
        f"{rel}: записан в {LOCK_NAME}, но отсутствует"
        for rel in sorted(expected.keys() - actual.keys())
    ]
    return problems


def write_lock(root: Path | None = None) -> Path:
    """Перезаморозка: записать текущие хеши frozen/ в lock (осознанно, с issue)."""
    root = root or FROZEN
    files = frozen_hashes(root)
    path = root / LOCK_NAME
    lock = {"schema": LOCK_SCHEMA, "fingerprint": hash_obj(files), "files": files}
    path.write_text(json.dumps(lock, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _git(*args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def manifest_pins(root: Path | None = None) -> dict[str, Any]:
    """Блоки манифеста: frozen (хеши + fingerprint), repo (коммит, uv.lock), models."""
    root = root or FROZEN
    files = frozen_hashes(root)
    status = _git("status", "--porcelain", "--untracked-files=no")
    uv_lock = REPO / "uv.lock"
    placeholders = sorted(
        m.name
        for m in load_roster(root / "llm.json").values()
        if m.revision == PLACEHOLDER_REVISION
    )
    return {
        "frozen": {
            "lock_sha256": sha256_file(root / LOCK_NAME),
            "fingerprint": hash_obj(files),
            "files": files,
        },
        "repo": {
            "commit": _git("rev-parse", "HEAD"),
            "dirty": None if status is None else bool(status),
            "uv_lock_sha256": sha256_file(uv_lock) if uv_lock.exists() else None,
        },
        "models": {
            "roster_sha256": files.get("llm.json"),
            "legal_customer_sha256": files.get("legal_customer.json"),
            "legal_customer": load_legal_customer(root / "legal_customer.json").as_dict(),
            "placeholders": placeholders,
            "pinned": not placeholders,
        },
    }
