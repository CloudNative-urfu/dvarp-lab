# Tasks

## Implementation

- [x] Add `--copies-root` and per-stand `copy_root` launch paths.
- [x] Add per-stand DB URLs and merged DB env.
- [x] Add phase plan/`--phase` selection and unique run ids.
- [x] Add per-stand merge into `LAB_STANDS_MERGED_DB_URL`.
- [x] Add `campaigns/micro-v5-phases.json` (96 episodes).
- [x] Add targeted tests and docs.

## Validation

- [x] `uv run pytest -q tests/test_stands.py`
- [x] `uv run pytest -q` (670 passed, 11 skipped, 22 subtests)
- [x] `openspec validate --all` (84 passed)
- [x] ruff check/format (nixpkgs)
