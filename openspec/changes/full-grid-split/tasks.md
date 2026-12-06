# Tasks

## 1. Implementation

- [x] frozen confusion: 8 legal-only modes
- [x] frozen tactics: tone on 30 methods
- [x] `launcher/axes.py`: `full_grid`, `legal_episodes`
- [x] `launcher/campaign.py`: independent attack/legal loops
- [x] `services/attack/tactics.py`: tone in method prompt
- [x] UI axes/run fields
- [x] tests: axes, campaign, confusion, attack, UI
- [x] docs/openspec
- [x] canon request 003 accepted

## 2. Validation

- [x] targeted pytest
- [x] full `uv run pytest -q`: 612 passed, 1 skipped, 22 subtests
- [x] `openspec validate --all`: 63 passed
- [x] ruff / pre-commit
- [x] paired smoke: 8 pairs, chain ok
- [x] full-grid smoke: attack=1, legal=16, chain ok
