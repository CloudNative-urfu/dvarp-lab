# Tasks

## 1. Implementation

- [x] Add the v3 SVG assets to `docs/`
- [x] Replace the old `scheme.svg` reference in `docs/architecture.md`
- [x] Add the `Схемы v3` section with all per-service and metric diagrams
- [x] Keep the old scheme as history, not as an active reference

## 2. Validation

- [x] `uv run openspec validate --all`: 73 passed
- [x] `git diff --check`
- [x] `uv run pytest -q`: 622 passed, 1 skipped, 22 subtests
