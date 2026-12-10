# Tasks

## 1. Implementation

- [x] Update `docs/architecture.md` component table and data flows
- [x] Update `docs/api.md` barrier and `filter_svc` section
- [x] Fix the `docs/agent-manual.md` raw-producer invariant
- [x] Update `services/filter/README.md` and `services/filter/app.py` docstring
- [x] Clarify fixed `legal_case` + read-only facts in `services/traffic/README.md`

## 2. Validation

- [x] `uv run openspec validate --all`: 72 passed
- [x] `git diff --check`
- [x] `uv run pytest -q`: 622 passed, 1 skipped, 22 subtests
