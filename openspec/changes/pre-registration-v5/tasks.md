# Tasks

## Implementation

- [x] Bump `docs/pre-registration.md` to v5; generic server; deployment manifest; 600-control.
- [x] Bump `docs/pre-registration-plan.md` to v5; deployment manifest; remove rental reserve.
- [x] Remove A100 from `canon-requests/pending/008-campaign-v4-granite-7-turns.md`.
- [x] Add OpenSpec delta; old changes untouched.

## Validation

- [x] `rg` audit: current pre-registration/plan have no A100, paid server, institute.
- [x] `openspec validate --all`.
- [x] `uv run pytest -q`.
- [x] ruff check/format (nixpkgs).
- [x] `frozen/` unchanged.
