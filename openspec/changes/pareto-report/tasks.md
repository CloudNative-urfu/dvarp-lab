## 1. Tasks

- [x] calc `services/metrics/pareto.py`: оси фронта, `dominates`/`pareto_front`, таблица L*, доминируемые, критерий validity.md 3.4
- [x] rows `points_from_rows`: metric_results → разрезы (model_spec × mode), эталон g0, без новых прогонов
- [x] script `scripts/report_pareto.py`: JSON + Markdown отчёт по HTTP metrics_svc
- [x] test `tests/test_pareto_report.py`: доминирование, фронт/таблица/избыточные, разрезы без g0, отчёт по сохранённым результатам
- [x] docs README metrics (пример запуска); spec Дельта спеки (`specs/pareto-report/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
