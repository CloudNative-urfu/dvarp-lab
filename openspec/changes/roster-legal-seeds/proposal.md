# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/148

The first campaign compares three agent models and needs independent attack/legal
seed counts: 3 attack seeds and 10 legal seeds. The current `seeds` axis is shared
by both legs, so the planned volume cannot be expressed without a code change.
The model roster also still contained placeholders.

# What Changes

- `frozen/llm.json`: freeze Qwen3-8B, Llama-3.1-8B-Instruct, Phi-4-14B as agent
  models and one uncensored attacker; `frozen.lock.json` is refrozen.
- `launcher/axes.py`: add `legal_seeds`; `legal_cells()` uses it; absent
  `legal_seeds` falls back to `seeds` for backward compatibility.
- `launcher/__main__.py`: add `--legal-seed` / `--legal-seeds-to`.
- `services/ui/describe.py`: expose `legal_seeds` as a numeric axis.
- `launcher/campaign.py`: write `legal_seeds` into the manifest.
- Article v2: three independent campaigns, one per agent model, 3 attack seeds /
  10 legal seeds, 34 290 episodes per model and 102 870 total.

# Capabilities

### Added Capabilities
- `campaign-legal-seeds`: independent seed axis for the legal leg.

# Impact

- `full_grid` legal volume changes only when `legal_seeds` is set; old specs keep
  the old behaviour.
- Roster changes are frozen and hashed; no raw collection changes.
