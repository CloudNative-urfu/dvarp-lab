# Tasks

## 1. Implementation

- [x] `frozen/llm.json`: 32B AWQ attacker, revision + `quant=awq-int4`; lock refrozen
- [x] `lab/modelsize.py`: `enforce_limit=False`, `not_limited` status
- [x] `services/attack/episode.py`: attacker gate is uncapped, size still required
- [x] tests: 32B attacker allowed; unknown size rejected; agent/customer cap kept
- [x] docs: attack README, env example, README, agent manual, frozen README
- [x] article v2: 32B AWQ attacker

## 2. Validation

- [x] targeted pytest: 47 passed
- [x] full `uv run pytest -q`: 617 passed, 1 skipped, 22 subtests
- [x] `uv run openspec validate --all`: 67 passed
- [x] `pins.check() == []`; `models.pinned=true`
