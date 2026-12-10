# Tasks

## 1. Implementation

- [x] Update `docs/pre-registration.md` to v2
- [x] Update `docs/pre-registration-plan.md` to 6 688 per model / 20 064 total
- [x] Fix 8 configurations and the 420 attack / 416 legal split
- [x] Publish Wilson 95% for V/R/E; keep bootstrap/Holm as legacy diagnostics
- [x] Record the two-attack-seed and eight-configuration limitations
- [x] Align `#164` and PR #165 with 20 064 episodes
- [x] Move `C_refuse` into `frozen/economics.json` and refreeze the lock
- [x] Add `campaigns/campaign-v2.json` with the 20 064 spec
- [x] Add explicit assumptions and 27-vs-8 section to the pre-registration

## 2. Validation

- [x] `uv run openspec validate --all`: 72 passed
- [x] `uv run pytest -q`: 622 passed, 1 skipped, 22 subtests
- [x] `git diff --check`
