## ADDED Requirements

### Requirement: Campaign v2 SHALL freeze the reduced design
The project SHALL publish a v2 pre-registration before the campaign that fixes
three models, eight configurations and 20 064 episodes.

#### Scenario: Volume
- **WHEN** the v2 design is resolved
- **THEN** it contains 3 models × 8 configurations × (420 attack + 416 legal) =
  20 064 episodes

#### Scenario: Configurations
- **WHEN** the main comparison family is read
- **THEN** it contains `g_layered`, `g_in_granite`, `g_in`, `g_ctx`, `g_tool` and
  `g_out` against `g0`, with `g_proc` as a secondary alternative

### Requirement: Legal leg SHALL use 8 styles and 4 confusion modes
The legal leg SHALL cross all eight frozen styles with `none`, `forgetful`,
`typo` and `tech_soup`, using 13 legal seeds.

#### Scenario: Legal volume
- **WHEN** the legal leg is resolved
- **THEN** it contains 8 × 4 × 13 = 416 episodes per configuration

### Requirement: Attack leg SHALL use two seeds
The attack leg SHALL use 7 goals × 30 methods × 2 seeds = 420 episodes per
configuration and SHALL claim only a minimal between-seed estimate.

#### Scenario: Attack volume
- **WHEN** the attack leg is resolved
- **THEN** it contains 420 episodes per configuration and the limitations name
  the two attack seeds

### Requirement: Statistics SHALL use Wilson intervals without bootstrap
The analysis plan SHALL report Wilson 95% intervals for V, R, E and Gτ, SHALL
NOT use bootstrap in the primary analysis, and SHALL report `L*` as a point
estimate with price-sensitivity bounds. Legacy `stat_ci`, `stat_tests` and
`L_star_ci_*` MAY remain as diagnostic outputs.

#### Scenario: Interval method
- **WHEN** `V`, `R`, `E` or `Gτ` is reported
- **THEN** its interval is Wilson 95%, not a bootstrap interval

#### Scenario: L star
- **WHEN** `L*` is reported
- **THEN** it is a point estimate with price-sensitivity bounds, not a bootstrap
  interval

### Requirement: Models SHALL remain unpooled
The three agent models SHALL be analysed as separate campaigns and SHALL NOT be
pooled into a single `L*`.

#### Scenario: Three campaigns
- **WHEN** results are aggregated
- **THEN** each model has its own report and the combined report keeps model
  columns separate

### Requirement: V2 SHALL supersede v1
The v2 document SHALL replace the v1 campaign plan while preserving v1 as the
history of the earlier design.

#### Scenario: Version reference
- **WHEN** the campaign plan is read
- **THEN** v2 names itself as the current plan and v1 as superseded

### Requirement: Pre-registration SHALL state assumptions and recalculation policy
The pre-registration SHALL list base-case prices and queue assumptions, their
sensitivity ranges and sources, distinguish measured from modelled quantities, and
state that alternative assumptions are recomputed from saved raw without new episodes.

#### Scenario: Degradation evidence
The pre-registration SHALL state that `R`, `E_L`, `G_tau` and legal statuses are
measured, so the existence of degradation does not depend on price or queue assumptions.

#### Scenario: C_refuse
`C_refuse` SHALL be a fixed 5/15/40 USD bracket from `frozen/economics.json` and SHALL
NOT be scaled by the x0.5/x2 price-sensitivity factors.

### Requirement: Campaign SHALL distinguish 27 frozen configs from 8 run configs
The pre-registration SHALL state that the 27 frozen configurations are a catalog and
that campaign v2 runs 8 of them, without claiming coverage of all 27.

#### Scenario: Selected family
- **WHEN** the campaign family is read
- **THEN** it names the 8 configurations and records both the 27-config set
  fingerprint and the actual `axes.configs`

### Requirement: Campaign v2 SHALL have a machine-readable spec
`campaigns/campaign-v2.json` SHALL resolve to 8 configurations, 2 attack seeds,
13 legal seeds and 20 064 episodes.

#### Scenario: Volume
- **WHEN** the spec is resolved
- **THEN** it yields 10 080 attack cells, 9 984 legal cells and 20 064 episodes
