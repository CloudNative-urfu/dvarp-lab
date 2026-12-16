# Tasks

## Implementation

- [x] Freeze wolf attacker in `frozen/llm.json` and refreeze `frozen.lock.json`.
- [x] Update `frozen/README.md`.
- [x] Bump `docs/pre-registration.md` to v6 (one-model, wolf, 20–24 stands, 200-control).
- [x] Bump `docs/pre-registration-plan.md` to v6.
- [x] Add `campaigns/campaign-v6-qwen.json` and spec test.
- [x] Update README/docs references.
- [x] Add OpenSpec delta.

## Validation

- [x] `uv run python -c "from launcher import pins; print(pins.check())"` → `[]`
- [x] `uv run pytest -q tests/test_frozen_pins.py tests/test_campaign_v6_qwen_spec.py`
- [x] `uv run pytest -q`
- [x] `openspec validate --all`
- [x] ruff check/format (nixpkgs)
- [ ] PR opened; merge separately.
