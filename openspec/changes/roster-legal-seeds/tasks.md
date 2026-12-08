# Tasks

## 1. Implementation

- [x] `frozen/llm.json`: 3 agent models + 1 attacker; `frozen.lock.json` refrozen
- [x] `launcher/axes.py`: `legal_seeds`, fallback to `seeds`, legal cells
- [x] `launcher/campaign.py`: manifest records `legal_seeds`
- [x] `launcher/__main__.py`: `--legal-seed` / `--legal-seeds-to`
- [x] `services/ui/describe.py`: `legal_seeds` axis
- [x] tests: axes, campaign, UI
- [x] docs: launcher/API/frozen/agent-manual
- [x] article v2: three campaigns, 3/10 seeds, per-model results

## 2. Validation

- [x] targeted pytest: 40 passed
- [x] full `uv run pytest -q`: 617 passed, 1 skipped, 22 subtests
- [x] `uv run openspec validate --all`: 66 passed
- [x] `pins.check() == []`; `models.pinned=true`
