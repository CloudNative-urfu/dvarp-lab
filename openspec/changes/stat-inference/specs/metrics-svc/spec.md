## ADDED Requirements

### Requirement: Statistical inference for V, R and L*
metrics_svc SHALL publish per group, computed from the saved runs without new
runs: bootstrap CIs for V, R, dV and L* resampling `(run_id, seed)` groups
jointly for the configuration and g0 (paired structure), deterministic by the
plan seed; a power analysis (MDE for V and R at the observed leg sizes and the
episode count needed for the practical-effect threshold); the family of primary
comparisons (dV, dR against g0 of the same cut) with Holm and BH adjusted
p-values and practical significance |effect| ≥ delta_min; and the statistical
plan for pre-registration §8. The number of independent attack-leg scenarios
(goals × methods × tones) SHALL be published as `n_scenarios` (OVR-59).
Episodes without `(run_id, seed)` do not enter the bootstrap.

#### Scenario: CI and effects published
- **WHEN** `/compute` runs over runs with fixed seeds for a config and g0
- **THEN** `/metrics/{config}` has `stat_ci` (with `V/R/dV/L*` low/high),
  `power`, `stat_tests` (Holm/BH adjusted) and `stat_plan`, equal to `/preview`

#### Scenario: Bootstrap is deterministic
- **WHEN** the same episodes are bootstrapped twice
- **THEN** the CI values are identical; resampling with another seed is not
  part of the plan

#### Scenario: No paired seed groups
- **WHEN** the configuration and g0 share no `(run_id, seed)` group
- **THEN** `stat_ci` and the flattened CI rows are null, other rows stay

#### Scenario: Multiple comparisons corrected
- **WHEN** several configurations are compared with g0 on dV and dR
- **THEN** `stat_tests.entries` carry `p`, `p_holm`, `p_bh` and
  `significant_holm` computed over the whole family, and `practical` flags
  effects reaching `delta_min`
