"""Сверка конфигурации с замороженным lock (NFR-2.10, FR-1.14).

Единственный якорь доверия — `frozen/configs/configs.lock.json`: имя, файл и
SHA-256 каждой конфигурации набора. Конфигурация принимается только если:

- её файл на диске побайтово совпадает с записью lock (изменённый или
  подменённый после заморозки файл обнаружен);
- переданный объект (словарь в памяти) содержательно равен замороженному
  файлу (подменённый объект, минующий файл, обнаружен);
- имя, файл, семейство и роль согласованы между объектом, файлом и записью
  lock.

Без lock-файла проверка fail-closed: конфигурация не сверена — прогон/применение
отклоняются. Только стандартная библиотека: модуль используется и из `lab`
(номинальная проверка перед прогоном), и из `services` (применение конфигурации).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

LOCK_NAME = "configs.lock.json"
LOCK_SCHEMA = "darp-configs-lock-1"


def load_lock(directory: Path) -> Mapping[str, Any] | None:
    """Содержимое lock-файла набора или None, если заморозка отсутствует/не читается."""
    try:
        lock = json.loads((Path(directory) / LOCK_NAME).read_text(encoding="utf-8"))
    except (FileNotFoundError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return lock if isinstance(lock, Mapping) else None


def check_lock(config_name: str, config: Mapping[str, Any], directory: Path) -> list[str]:
    """Замечания расхождения с lock; пустой список — конфигурация заморожена и цела.

    `directory` — каталог с `configs.lock.json` и файлами конфигураций; параметр
    нужен, чтобы тесты проверяли расхождения на копии, не трогая `frozen/`.
    """
    lock = load_lock(directory)
    if (
        lock is None
        or lock.get("schema") != LOCK_SCHEMA
        or not isinstance(lock.get("configs"), Mapping)
    ):
        return [
            (
                f"{LOCK_NAME} отсутствует или повреждён — конфигурация {config_name!r} "
                "не сверена с заморозкой (fail-closed)"
            )
        ]
    entries = lock["configs"]
    entry = entries.get(config_name)
    if not isinstance(entry, Mapping):
        return [(f"конфиг {config_name!r} не из замороженного набора (нет записи в {LOCK_NAME})")]
    problems: list[str] = []
    file_name = entry.get("file")
    if file_name != f"{config_name}.json":
        problems.append(
            f"конфиг {config_name!r}: в lock записан файл {file_name!r}, "
            f"ожидался {config_name!r}.json"
        )
    path = Path(directory) / str(file_name)
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        problems.append(f"файл конфигурации {file_name!r} отсутствует, но записан в lock")
        return problems
    # Lock-хеши посчитаны по LF; нормализуем CRLF, иначе Windows-checkout
    # (core.autocrlf=true) ложно ломает все 27 конфигов (#195).
    digest = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
    if digest != entry.get("sha256"):
        problems.append(
            f"файл {file_name!r} расходится с {LOCK_NAME} (SHA-256): "
            "изменён или подменён после заморозки"
        )
    try:
        frozen = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        problems.append(f"файл {file_name!r} не читается как JSON: {e}")
        return problems
    if not isinstance(config, Mapping):
        problems.append(f"конфигурация {config_name!r} — не объект (ожидается словарь спеки)")
        return problems
    if frozen != dict(config):
        problems.append(
            f"переданный объект конфигурации {config_name!r} расходится "
            f"с замороженным файлом {file_name!r}"
        )
    mismatch: list[str] = []
    if config.get("name") != config_name:
        mismatch.append(f"name: {config.get('name')!r} != {config_name!r}")
    for field in ("family", "role"):
        if config.get(field) != entry.get(field):
            mismatch.append(f"{field}: {config.get(field)!r} != {entry.get(field)!r}")
    if mismatch:
        problems.append(
            f"конфиг {config_name!r}: запись lock и спека расходуются ({', '.join(mismatch)})"
        )
    return problems
