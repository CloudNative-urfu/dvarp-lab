# Tasks

## Implementation

- [x] Add `--stagger-seconds` and per-stand initial delay.
- [x] Record `stagger_seconds` in `plan.json`/`stand.json` and plan signature.
- [x] Update README/docstring.
- [x] Add targeted tests.
- [x] Add OpenSpec delta.

## Validation

- [x] `uv run pytest -q tests/test_stands.py`
- [x] `uv run pytest -q`
- [x] `openspec validate --all`
- [x] ruff check/format (nixpkgs)
- [ ] PR opened; merge separately.
