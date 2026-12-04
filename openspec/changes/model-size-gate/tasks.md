## 1. Tasks

- [x] helper `lab/modelsize.py`: `check_model_size`/`parse_params_b`/`SizeVerdict`/`gate_endpoint` (перенос из shop/llm/settings)
- [x] shop `settings.check_model_size` — обёртка над helper с `LLMConfigError`, API сохранён
- [x] gates `traffic/episode` (`LAB_CUSTOMER_LLM_*`) и `attack/episode` (`LAB_ATTACKER_LLM_*`): локальный — fail-closed, remote — не гейтится
- [x] test `tests/test_model_size_gate.py`: >16B отклоняется, неизвестный размер отклоняется, remote с маркировкой, размер из имени/env; test_remote_llm — params для локальной ноги
- [x] docs README traffic/attack, `.env.example`; spec Дельта спеки (`specs/nominal/spec.md`)

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
