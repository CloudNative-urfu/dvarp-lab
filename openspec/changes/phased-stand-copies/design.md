# Design

## Копии и состояние

Campaign root хранит `plan.json`, `stand_NN/` с state (`runs/`, `raw/`, `shop.db`)
и итоговый `merged/`. `--copies-root` задаёт каталог, в котором находятся 8 полных
git-копий `stand_NN`; `Stand.copy_root` используется для `cwd` uvicorn и
`python -m launcher`. Preflight требует, чтобы HEAD каждой копии совпадал с
главным repo и tracked-файлы были чистыми. Один общий Python-venv допустим:
процессы запускаются из копии, зависимости берутся из общего `sys.executable`.

## Базы

При per-stand режиме каждый стенд получает один URL и использует его и для
`LAB_RAW_DB_URL`, и для `LAB_METRICS_DB_URL`. Схемы и `search_path` не нужны.
Список задаётся `LAB_STANDS_DB_URLS` (JSON-массив или строки/запятые) либо
`LAB_STANDS_DB_URL_TEMPLATE` с `{stand}`/`{stand:02d}`. В `plan.json` хранятся
идентификаторы БД без пароля; при повторном запуске список должен совпасть.
`LAB_STANDS_MERGED_DB_URL` обязан отличаться от рабочей БД стенда; merge проверяет
это до создания таблиц.

## Фазы

`--phases` принимает `{"campaign": "...", "phases": [{"name": "...", "spec": {...}}]}`.
Каждая spec обязана быть `full_grid`; её `legs` ограничивает фазу attack/legal.
`plan_phases` вызывает `plan_units` с префиксом `campaign-<phase-slug>`, поэтому
`run_id`, episode IDs и manifests разных моделей не пересекаются. `plan.json`
содержит все фазы и все units; `--phase` фильтрует units, поднимает все 8
стендов и после завершения не делает merge. Итоговый `--merge-only` проверяет
все manifests и chains всех фаз.

## Совместимость

Без `--copies-root`, `--phases` и per-stand env поведение прежнее: один root,
SQLite на стенд или схемы `stand_NN` одной PostgreSQL-БД, один полный
`--spec` с автоматическим merge. Старые `plan.json` читаются через
`plan_db_mode`; новые ключи не ломают `--merge-only`.
