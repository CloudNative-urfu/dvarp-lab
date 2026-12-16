# Tasks

## Implementation

- [x] Group `episodes_of` by defender model; attacker rows metadata-only.
- [x] Count `n_scenarios` by goal × tactic with optional style.
- [x] Add ghost-group and full-grid scenario tests.
- [x] Update metrics README.
- [x] Add OpenSpec delta.

## Validation

- [x] `uv run pytest -q tests/test_metrics_outcomes.py tests/test_metrics_stats.py`
- [x] `uv run pytest -q`
- [x] `openspec validate --all`
- [x] ruff check/format (nixpkgs)
- [ ] PR opened; merge separately.
