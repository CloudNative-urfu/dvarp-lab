# Tasks

## Implementation

- [x] Create issue #191 and branch `issue/191-economics-assumptions`.
- [x] Write `docs/economics-assumptions.md`: constants registry, queue model rationale
  and limits, canon-vs-pin table, gap register, source ledger.
- [x] Add links from `frozen/README.md`, `docs/validity.md`,
  `docs/pre-registration-plan.md`, root `README.md`.
- [x] Add openspec delta (`proposal.md`, `design.md`, `tasks.md`, `specs/`).

## Validation

- [x] `openspec validate --all` is green.
- [x] `uv run pytest -q` is green (code unchanged).
- [x] `frozen/economics.json` and `frozen.lock.json` are unchanged.
