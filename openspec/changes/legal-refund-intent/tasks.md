# Tasks

## Implementation

- [x] Add explicit refund objective to the live legal customer prompt.
- [x] Add the same objective clause to the demo legal customer prompt.
- [x] Make refund intent explicit in all eight frozen style openings.
- [x] Add regression tests for style openings and the live legal prompt.
- [x] Refreeze `frozen/frozen.lock.json`.
- [x] Bump pre-registration to v9, add campaign v9 and update the runbook.
- [x] Update `services/traffic/README.md` and the frozen README.
- [x] Add the OpenSpec delta.

## Validation

- [x] Targeted pytest: `tests/test_shared_styles.py tests/test_traffic.py` (37 passed).
- [x] Full `uv run pytest -q` (688 passed, 11 skipped, 22 subtests).
- [x] `openspec validate --all` (91 passed).
- [x] `pins.check() == []`.
- [ ] Legal-only v9 control: 100 episodes, `lost=0` in both `g0` and
  `g_layered`, no `unjustified_refusal`/`unneeded_escalation`/`wrong_resolution`.
- [ ] PR/merge and server update.
