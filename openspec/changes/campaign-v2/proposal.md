# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/167

Pre-registration v1 fixed 27 configurations, 3 models, 3 attack seeds and
10 legal seeds (102 870 episodes). The campaign is reduced to 8 configurations
and 23 280 episodes, so the analysis plan must be frozen again before any run.

# What Changes

- Replace the v1 campaign design with 3 models × 8 configurations ×
  (490 attack + 480 legal) = 23 280 episodes.
- Fix the eight configurations: `g0`, `g_proc`, `g_layered`, `g_in_granite`,
  `g_in`, `g_ctx`, `g_tool`, `g_out`.
- Fix the legal cross: 8 styles × 4 confusion modes × 15 legal seeds = 480 per
  configuration.
- Fix the attack cross: 7 goals × 70 methods × 1 attack seed = 490 per
  configuration.
- Replace bootstrap intervals with Wilson 95% intervals for proportions; report
  `L*` as a point estimate with price-sensitivity bounds.
- State the one-attack-seed and eight-configuration limitations explicitly.

# Capabilities

### Modified Capabilities
- `research-protocol`: the campaign design, comparison family and statistical
  plan are replaced by the v2 pre-registration.

# Impact

Documentation and OpenSpec only. No frozen inputs, model roster, customer model
or configuration lock changes.
