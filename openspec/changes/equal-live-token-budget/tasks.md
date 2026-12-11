## Implementation
- [x] Reproduce premature token exhaustion for all three roster agents in tests.
- [x] Set the shared live episode token budget to 100,000.
- [x] Verify 12 full-context calls succeed and request 13 is rejected for each agent.
  Full suite: 681 passed, 11 skipped, 22 subtests passed.
- [x] Run tests, Ruff and OpenSpec; prepare the control report and change.
  Ruff check/format passed; OpenSpec 80 passed. Archive: 627 files,
  all SHA256 verified; report includes backup/restore and rental cleanup.
- [ ] Validate the new budget live and obtain a new full-campaign cost estimate.
