# Tasks

## Implementation

- [x] Rename `campaigns/campaign-v2.json` to `campaign-v5.json`.
- [x] Update `docs/pre-registration.md`.
- [x] Rename spec test file and test names to v5.
- [x] Add OpenSpec delta; old changes untouched.

## Validation

- [x] No active `campaign-v2.json` references outside historical OpenSpec changes.
- [x] `openspec validate --all`.
- [x] `uv run pytest -q`.
- [x] ruff check/format (nixpkgs).
