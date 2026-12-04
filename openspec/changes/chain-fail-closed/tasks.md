## 1. Tasks

- [x] gate `app._chain_defects`: прямое чтение `LAB_RAW_DIR/chain.jsonl` формулой `lab.chain`; нет файла — нет дефектов
- [x] fail-closed `/compute` и `/preview`: непустой `defects` → HTTP 409, metric_results не пишутся/не перезаписываются
- [x] test `tests/test_metrics_chain.py`: подмена payload, разрыв цепочки, согласованность preview, починка, ограничение обрезки хвоста
- [x] docs README metrics (гейт, ограничение DES-31); spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
