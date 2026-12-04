## 1. Tasks

- [x] formulas `LOO_LAYERS`, `marginal` (ΔF^marg, standalone-loss ℓ_h, κ_h, порог У3, статусы)
- [x] app строки `marginal_cost`/`kappa_h` у `g_layered`, `paired`
- [x] docs подписи UI, README metrics
- [x] test `tests/test_metrics_marginal.py`: LOO-пары, воспроизводимость по numerator, неполные данные
- [x] spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
