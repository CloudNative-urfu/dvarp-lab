# Tasks

## Implementation

- [x] Episode IDs include config; seed derivation unchanged; tests updated.
- [x] Shop outbox serialized with per-episode RLock; concurrency regression test.
- [x] CRLF-normalized config lock; `.gitattributes`; CRLF regression test.
- [x] Remote customer model allowed on non-local endpoint; local strict; test.
- [x] Reasoning off for live customer/attacker; request-body test.
- [x] UI run forwards `include_remote`; volume returns pairs/dialogues; progress uses units.
- [x] `scripts/smoke.py` without `/tmp/opencode`; regression test.
- [x] `scripts/dev.py` docstring matches argparse.
- [x] README onboarding notes; historical `/tmp/opencode` paths replaced.
- [x] OpenSpec delta.

## Validation

- [x] Targeted pytest: campaign, attacker_model, nominal, traffic, smoke, shop_service, ui.
- [x] Full pytest: 664 passed, 11 skipped, 22 subtests.
- [x] `openspec validate --all`: 80 passed.
- [x] `frozen/` unchanged.
- [x] Ruff check/format (nixpkgs).
