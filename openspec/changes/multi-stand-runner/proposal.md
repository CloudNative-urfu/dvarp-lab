## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/164

Кампания прегрегистрации v2 (20 064 эпизода, `docs/pre-registration.md`) должна идти
на 32 изолированных lab-стендах одной машины. Launcher гоняет один стенд и пишет
run_id по времени: параллельные стенды не делят работу, не продолжаются после сбоя
и не собираются в один raw для одного расчёта метрик.

## What Changes

- `scripts/stands.py`: N стендов по 5 сервисов без UI, свои порты, БД и каталоги;
  preflight (frozen, customer, loopback-LLM, порты, RAM, ulimit, диск, лимит
  соединений Postgres); шардирование `model × config × seed × leg` с закреплением
  единицы за стендом (`plan.json`); retry с перезапуском упавшего стенда; merge raw
  в один (SQLite или `public` Postgres) с проверкой полноты, дублей и пинов;
  manifest merge со списком per-stand цепочек; один расчёт метрик.
- `launcher` (full_grid): `legs`, фиксированный `run_id`, `stand_id`, `resume`.
- `metrics_svc`: `LAB_RAW_CHAINS` — проверка per-stand цепочек merged raw.

## Capabilities

### New Capabilities
- `multi-stand`: стенды, шардирование, merge, один расчёт метрик.

### Modified Capabilities
- `launcher-campaign`: legs, run_id, stand_id, resume.
- `metrics-svc`: проверка цепочек merged raw.

## Impact

Postgres-схемы стендов работают после #152 (драйвер `psycopg`, пул соединений);
без `LAB_STANDS_RAW_DB_URL` raw — SQLite на стенд. Модели — #153. Docker не добавляется.
