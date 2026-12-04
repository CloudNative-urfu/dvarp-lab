## 1. Tasks

- [x] outcomes `formulas.attack_outcomes` по правилам `evaluator.summarize`
- [x] blocked `Episode.blocked`, `Aggregate.blocked_attempts` (единица — policy-решение)
- [x] rows строки metric_results, подписи UI, README metrics
- [x] test `tests/test_metrics_outcomes.py`: API (preview = compute), словарь shop, пустая нога
- [x] spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
