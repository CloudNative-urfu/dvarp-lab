# Tasks

## Implementation

- [x] Move SVG to `docs/diagrams/v3/` and `legacy/`; update `architecture.md`.
- [x] Move `agent-manual.md`, `canon-drift-audit.md`, `lab-gap-review.md` to `docs/kb/`.
- [x] Add `docs/README.md` and `docs/kb/README.md`.
- [x] Rebase links in moved docs; update README, AGENTS, openspec config, frozen/metrics README.
- [x] Add README troubleshooting section.
- [x] Add OpenSpec delta; old changes untouched.

## Validation

- [x] No active old SVG/agent-manual paths outside historical changes.
- [x] Relative markdown links resolve.
- [x] `openspec validate --all`.
- [x] `uv run pytest -q`.
- [x] ruff check/format (nixpkgs).
- [x] `frozen/` unchanged.
