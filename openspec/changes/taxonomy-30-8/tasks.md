# Tasks

## 1. Implementation

- [x] canon request 002 accepted, dvarp#57 merged
- [x] `frozen/corpus/tactics.json`: 30 owner-selected methods
- [x] `frozen/styles.json`: 8 shared styles
- [x] `frozen/frozen.lock.json` refrozen
- [x] tests: attack methods, shared styles, traffic styles, attacker model
- [x] docs: frozen README, architecture, agent-manual, launcher README

## 2. Validation

- [x] targeted pytest: 86 passed
- [x] full `uv run pytest -q`: 601 passed, 1 skipped, 22 subtests
- [x] `openspec validate --all`: 62 passed
- [x] ruff / pre-commit

## 3. Smoke

- [x] `uv run python scripts/smoke.py`: 8 pairs, chain ok
