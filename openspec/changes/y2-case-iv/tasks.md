## 1. Tasks

- [x] calc `formulas.y2_case` (i)–(iv) по паре (dV, F); граница F = 0 → (iii), статусы i–iii сохранены
- [x] case (iv) `pays_below_threshold` в `l_star` и `l_star_real`; edge dV = 0, F < 0 (ECO-76) → `pays_at_any_price`
- [x] `pays_at` по направлению случая; `bounds` публикует `case`/`pays`, обратный порог вне L_star_min/max
- [x] test `tests/test_metrics_y2.py`: все четыре случая У2, edge dV = 0, публикация через API; golden/queue/seed — зелёные без правок
- [x] docs подписи UI, README metrics; spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
