## 1. Tasks

- [x] grid `aggregate` заполняет `queue_grid` и churn-член по ячейкам
- [x] verdict `bounds(queue_cells)`: `queue_cells`, `queue_robust`, `depends_on_queue`
- [x] rows строка `queue_robust`, подпись UI, README metrics
- [x] test сетка через aggregate/API (preview = compute), голос ячеек в вердикте
- [x] spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q tests/test_metrics_queue.py tests/test_metrics_service.py` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
