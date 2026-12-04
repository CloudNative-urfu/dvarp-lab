## 1. Tasks

- [x] calc `services/metrics/stats.py`: `two_proportion_z`, `holm`, `bh`, `mde`, `episodes_needed`, `power`, `bootstrap_ci` (парная структура, сид плана), `effect_tests`, `plan` §8
- [x] axes `extract`: `goal`/`tactic`/`style` из raw; `Aggregate.n_scenarios` (OVR-59)
- [x] rows `app`: `n_scenarios`, `stat_ci` (+плоские CI V/R/L*), `power`, `stat_tests`, `stat_plan`; raw-агрегат preview; подписи UI
- [x] test `tests/test_metrics_stats.py`: Holm/BH известные примеры, детерминизм bootstrap, вырожденные CI, MDE/объём, интеграция API
- [x] docs README metrics (таблица, инвариант, проверка); spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
