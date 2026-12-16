## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/202

Серверный мини-прогон v5 требует 8 изолированных копий `dvarp-lab`, у каждой своя
PostgreSQL-БД для raw+metrics, и шесть последовательных фаз: attack/legal для
Qwen3-8B, Ministral-3-8B и Granite-3.1-8B. Текущий `scripts/stands.py` запускает
все стенды из одного root, хранит raw в схемах `stand_NN` одной БД и планирует
только одну кампанию; он не связывает копии с отдельными БД и не умеет
фазовый запуск с общими model endpoints.

## What Changes

- `--copies-root`: сервисы и launcher стенда запускаются из `stand_NN`-копии,
  состояние остаётся в campaign root.
- `LAB_STANDS_DB_URLS` / `LAB_STANDS_DB_URL_TEMPLATE`: отдельная БД на стенд,
  raw и metrics — в одной БД стенда.
- `LAB_STANDS_MERGED_DB_URL`: отдельная итоговая БД для merge.
- `--phases FILE` и `--phase NAME`: несколько full_grid-спек в одном плане,
  разные `run_id`, запуск только выбранной фазы.
- `merge` читает все per-stand БД и публикует merged raw+metrics в отдельную БД.
- `campaigns/micro-v5-phases.json`: шесть фаз мини-кампании (8 конфигов, seeds 0–1,
  budget 7, по 16 эпизодов на фазу, 96 всего).
- Тесты и документация флагов/переменных.

## Capabilities

### New Capabilities
- `stand-copies`: запуск копий с отдельными БД и фазовыми планами.

### Modified Capabilities
<!-- none -->

## Impact

`scripts/stands.py`, `campaigns/`, README, `.env.example`, тесты. Сервисы, барьер
«только текст», frozen-характеристики и расчёт метрик не меняются.
