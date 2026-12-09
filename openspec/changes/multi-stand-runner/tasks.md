# Tasks

## 1. Implementation

- [x] launcher full_grid: `legs`, `run_id`, `stand_id`, `resume` с `-rK` для прерванных попыток
- [x] `scripts/stands.py`: стенды, preflight, plan, retry/restart, merge, метрики
- [x] metrics: `LAB_RAW_CHAINS`
- [x] tests: `tests/test_stands.py`, `tests/test_metrics_chain.py`
- [x] docs: README, launcher/metrics README, api, agent-manual

## 2. Validation

- [x] targeted pytest
- [x] stub e2e: 2 стенда (SQLite и Postgres), 8 стендов (176 эпизодов), 32 стенда (запуск/останов)
- [x] kill сервиса стенда посреди единицы: перезапуск стенда, `-r2`, merge без прерванной попытки
- [x] Ctrl-C: стенды и launcher'ы гасятся, порты свободны; повторный запуск продолжает
- [ ] 64 стенда на машине кампании (нужны #152, #153)
