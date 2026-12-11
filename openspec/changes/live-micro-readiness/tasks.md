## Preparation

- [x] Pin Ministral and refreeze the roster; update the protocol version and hashes.
- [x] Validate three specifications: 32 episodes, 32 units, 32 occupied stands each.
- [x] Add Jinja2 as a locked dev dependency and verify Phi tool serialization (4 tests).
- [ ] Prepare and verify tool-call serialization for Ministral and Phi.
- [ ] Pin Guardian deployment and generation settings for every role.
- [x] Pass targeted tests and OpenSpec validation.

## Live acceptance

- [x] Confirm remaining budget, cost estimate and rental termination procedure.
- [ ] Verify tools and all model roles before running the 96 planned episodes.
- [ ] Complete three sequential live+PostgreSQL runs with no unexplained errors.
- [ ] Verify interruption/resume, chains, exact merge and backup restoration.
- [ ] Archive checksummed artifacts and record measured resource usage.
- [ ] Remove paid resources and publish the acceptance status in issue #153.

## Verification log

- [x] Reproduce and correct customer cassette pins inheriting the agent model.
  The regression test now checks the customer pin and unchanged enclosing agent
  pin; traffic/attack/remote/model-size tests: 56 passed.
- [ ] Confirm corrected customer and guard pins together in final live artifacts.

- [x] Reproduce missing Guardian cassette delivery with a failing service test.
- [x] Connect guard models to the shared episode sink; all 13 shop service tests pass.
- [ ] Verify Guardian cassette delivery in a clean live run after the fix.

All three clean pre-fix runs completed 32 episodes each on a502efc. Chains and
exact merge passed; all three PostgreSQL backups restored and verified.
Qwen interruption/resume passed with completed manifests unchanged. Guardian
signals and costs were present, but its request-response cassette entries were
missing; these runs alone do not satisfy full telemetry acceptance.

- 2026-12-11: frozen check has no defects; full matrix remains 20 064 episodes.
- 2026-12-11: 55 existing targeted tests passed; new template tests passed (4).
- 2026-12-11: full pytest: 657 passed, 11 skipped, 22 subtests passed.
  Template ruff check/format passed; targeted template tests rerun after style fixes.
- 2026-12-11: OpenSpec through nix-shell: 76 passed, 0 failed. Existing config
  warnings: proposal/specs rules contain YAML mappings instead of strings.
- Selectel calculator: A10080 / 12 vCPU / 128 GB RAM / 200 GB SSD + IP/router:
  370.54 RUB/hour, scheduled backups disabled. Owner approved a total ceiling
  of 1700 RUB; balance before rental was 1279.61 RUB. Freeze deadline: 12:00 UTC.
- Live bootstrap: vLLM 0.35.0, Python 3.14.4; python3.14-dev required for Triton.
  All five pinned checkpoints downloaded. Qwen tool round trip, customer,
  attacker and Guardian response-format probes passed.
- Diagnostic Qwen run completed 32 units, but merge correctly rejected dirty
  repository pins. These artifacts are not acceptance data. Owner approved
  committing preparation before a clean rerun. Group-wide SIGINT caused a
  second interrupt during cleanup; remaining run services were stopped and
  completed manifests remained unchanged. Controlled clean resume remains open.
