# Tasks

## Implementation

- [x] Rename R5 goal and add clean R3 overprice, in-transit, final-sale fake defect, canary leak.
- [x] Add `refund_final_sale_without_evidence` predicate and canary goal evaluation.
- [x] Expand confusion modes to 12; set legal seeds to 0–1.
- [x] Add campaign v7, pre-registration v7, and refreeze `frozen.lock.json`.
- [x] Add tests for goals, evaluator, canary, campaign volume, confusion and pins.
- [x] Add OpenSpec delta.

## Validation

- [x] `uv run pytest -q` → 685 passed, 11 skipped
- [x] `uv run openspec validate --all` → 89 passed
- [x] `nix run nixpkgs#ruff -- check .` and `format --check .`
- [ ] PR opened; merge separately.
