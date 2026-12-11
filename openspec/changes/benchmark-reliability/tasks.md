## TODO
- [x] Reproduce timeout, connection and HTTP failure categories in offline tests.
  Includes a real slow loopback HTTP server, not only mocked transport.
- [x] Verify numeric failure telemetry and absence of secrets/response bodies.
- [x] Test incremental failure detection, partial lines and model_limit exclusion.
- [x] Add coordinator fail-fast and strict RAM flags with tests.
- [x] Verify the fixed1000-cell matrix at8 stands without duplicates or changed axes.
- [x] Run targeted/full tests and OpenSpec; document commands and remaining live checks.
  678 passed,11 skipped,22 subtests. Ruff check/format passed;
  OpenSpec79 passed. Read-only scan of the real archive detects Qwen/Phi
  failures and accepts Ministral. Existing OpenSpec warnings remain.
- [x] Agree token budget and rental ceiling before a new live validation.
  Owner approved Phi64 at 24,000 tokens / 8 stands within 450 RUB. Control:
  64 finals, zero model errors, 20 token limits; chains/pins/merge/restore verified.
  Resources deleted, empty lists verified 2026-12-11T14:03:59Z; conservative
  control cost estimate below 269 RUB, actual debit not separately verified.
  Subsequent shared-budget change: equal-live-token-budget; live check pending.
