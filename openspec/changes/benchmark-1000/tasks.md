## Preparation
- [x] Add failing tests for composite planning, then implement global balancing.
- [x] Verify1000 unique cells,334/333/333 volumes and complete marginal axis coverage.
- [x] Generate fixed specifications before rental.
- [x] Add append-only phase timestamps.
- [x] Run full tests, PostgreSQL checks and OpenSpec; commit clean preparation.
  2026-12-11:662 passed,11 skipped,22 subtests; live PostgreSQL backup tests13
  passed without skips. Ruff check/format and OpenSpec benchmark-1000 passed.
- [x] Prepare resource sampling, restore databases and a bounded rental window.

## Execution
- [x] Execute within1000 RUB, preserving partial attempts if deadline is reached.
  All1000 finals collected; success criterion FAILED:1 Qwen and163 Phi
  episodes with LLMUnavailable. No reruns or silent exclusions.
- [x] Verify chains, cassette identities, exact merge and backup restoration.
  All three blocks passed integrity checks and verified PostgreSQL restore.
- [x] Remove all paid resources and publish measurements with limitations.
  Empty server/volume/IP/router lists confirmed12:53:38 UTC. Estimated rental
  below550 RUB; actual billing not yet confirmed. Report:docs/benchmark-1000.md.
