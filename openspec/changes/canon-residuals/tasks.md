## 1. Tasks

- [x] filter `/finalize` дописывает `episode_final` в chain; общий канонический payload в `lab/telemetry.py`
- [x] metrics: missing/empty chain при непустой raw DB — дефект; сверка SQL-финалов с chain-записями
- [x] У2: `F=0` при `dV<=0` — case (iv); golden/README обновлены
- [x] stats: точка L* по полной выборке; `mde`/`episodes_needed` учитывают `alpha`/`power`
- [x] modelsize: remote не гейтится при некорректном `*_PARAMS_B`
- [x] тесты: удаление chain, подмена SQL-финала, удаление final-записи, граница `F=0`, custom alpha/power, remote invalid params
- [x] docs: README filter/metrics, agent-manual; spec-дельты

## 2. Validation

- [x] `uv run pytest -q` зелёный
- [x] ruff (check + format), `openspec validate --all` зелёные
