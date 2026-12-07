# Tasks

## 1. Canon

- [x] dvarp#76: remaining canon residuals merged
- [x] canon request 005 accepted

## 2. Frozen metadata

- [x] `frozen/styles.json`: legal-only wording
- [x] `frozen/corpus/tactics.json`: tone in method, legal-only styles
- [x] `frozen/economics.json`: measured `w_A`
- [x] `frozen/README.md`: attack/legal axes and invariant
- [x] `frozen/frozen.lock.json` refrozen

## 3. Validation

- [x] `pins.check() == []`
- [x] targeted frozen/style/attack tests: 52 passed
- [x] full `uv run pytest -q`: 612 passed, 1 skipped, 22 subtests
- [x] `openspec validate --all`: 64 passed
- [x] pre-commit
