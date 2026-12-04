## ADDED Requirements

### Requirement: Chain gate covers finals and missing chain
metrics_svc SHALL fail closed before `/compute` and `/preview` when
`LAB_RAW_DIR/chain.jsonl` is missing or empty while the raw DB contains turns,
or when any SQL `episode_finals` row is not confirmed by the latest matching
`episode_final` chain payload. A mismatch, missing final record, or final record
without a SQL row SHALL produce HTTP 409 and SHALL NOT write or overwrite
`metric_results`.

#### Scenario: Missing chain after runs
- **WHEN** the raw DB has turns but `chain.jsonl` is absent or empty
- **THEN** both endpoints return 409 and no metric rows are written

#### Scenario: Forged final rejected
- **WHEN** an `episode_finals` row differs from its chain payload
- **THEN** both endpoints return 409 naming the final as changed

#### Scenario: Final chain entry removed
- **WHEN** a final exists in SQL but its chain payload was removed
- **THEN** both endpoints return 409 and no metric rows are written

### Requirement: Y2 zero numerator boundary
`l_star` and `l_star_real` SHALL classify `dV <= 0` with `F <= 0` as Y2 case
(iv), including `F = 0`. At `F = 0` the formal `L* = 0`; `pays_at` SHALL return
False for every non-negative violation price. At `dV = 0, F = 0` the status
SHALL remain `no_safety_gain`.

#### Scenario: F zero with more violations
- **WHEN** `dV < 0` and `F = 0`
- **THEN** `case` is `iv`, `L* = 0`, status is `pays_below_threshold`, and
  `pays_at` is False

#### Scenario: Flat zero keeps old status
- **WHEN** `dV = 0` and `F = 0`
- **THEN** `case` is `iv` and status remains `no_safety_gain`

### Requirement: Statistical point and requested alpha/power
`bootstrap_ci` SHALL publish the full-sample L* point next to its percentile CI.
`mde` and `episodes_needed` SHALL use the `alpha` and `power` arguments rather
than only the module defaults.

#### Scenario: Full-sample L* point
- **WHEN** bootstrap resamples contain a positive threshold for the configuration
- **THEN** `stat_ci.L_star.point` is the L* computed over all paired episodes

#### Scenario: Custom alpha and power
- **WHEN** `mde`/`episodes_needed` are called with stricter `alpha` or higher
  `power`
- **THEN** the MDE and required episode count increase
