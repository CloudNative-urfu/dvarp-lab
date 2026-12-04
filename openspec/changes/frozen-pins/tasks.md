## 1. Tasks

- [x] lock `frozen/frozen.lock.json`, `launcher/pins.py` (check / write_lock / manifest_pins)
- [x] gate сверка с lock в `run_campaign` до первой ячейки
- [x] manifest блоки `frozen`, `repo`, `models`
- [x] todo `TODO(#84)` в коде и тесте, `models.pinned`
- [x] docs README launcher и frozen
- [x] test `tests/test_frozen_pins.py`
- [x] spec Дельта спеки (`specs/launcher-campaign/spec.md`)
- [ ] roster реальные модели и ревизии весов в `frozen/llm.json` — после #84

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
