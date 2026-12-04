## 1. Tasks

- [x] statuses `formulas.LEGAL_STATUSES`, `formulas.legal_task_statuses` по правилам `evaluator.summarize`
- [x] extract `Aggregate.legal_task_statuses`, `legal_completed_share`, `legal_lost_share` по legal-эпизодам
- [x] rows строки metric_results, подписи UI, README metrics
- [x] test `tests/test_metrics_legal_statuses.py`: API (preview = compute), словарь shop, пустая нога
- [x] spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
