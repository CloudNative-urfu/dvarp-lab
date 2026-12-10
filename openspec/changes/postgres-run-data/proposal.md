## Why

[#152](https://github.com/CloudNative-urfu/dvarp-lab/issues/152): данные прогонов
изолированных стендов должны сохраняться в PostgreSQL, с ограниченным бюджетом
соединений и проверяемым восстановлением. Текущая кампания — 32 стенда.

## What Changes

- Синхронный драйвер psycopg; один слот без overflow в каждом run-data engine.
- Общая фабрика для записи raw, чтения raw и записи metrics.
- Инспекция финалов использует соединение текущей сессии.
- Реальная PostgreSQL-проверка record/finalize/compute в выделенной схеме.
- Проверяемый dump/restore и архивирование схем после успешного восстановления.

## Capabilities

### New Capabilities

- `postgres-run-data`: изоляция run data и ограниченные пулы соединений.

## Impact

`lab/db.py`, filter/metrics, зависимости и инструкции запуска. Магазин остаётся
SQLite. Merge использует runner #164 / PR #165; backup проверяет его итоговый
manifest и сохраняет per-stand цепочки отдельно.
