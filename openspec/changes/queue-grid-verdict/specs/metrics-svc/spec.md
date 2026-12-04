## ADDED Requirements

### Requirement: Queue grid in the break-even verdict
metrics_svc SHALL publish `queue_grid` with the 9 cells ρ₀ × p_att of the economics
pin for every computed group, and SHALL check the break-even verdict over these
cells: L* per cell at base prices (`break_even.queue_cells`), `queue_robust`, and
`decision_at_L_viol` = `depends_on_queue` when only the queue scenarios disagree.

#### Scenario: Grid published
- **WHEN** `/compute` or `/preview` runs over stored episodes
- **THEN** `queue_grid` has 9 keys like `0.3|0.01` with `rho`, `P_abandon`, `stable`,
  and both endpoints return the same grid for the same inputs

#### Scenario: Verdict depends on the queue
- **WHEN** all price bounds agree at a violation price but a grid cell does not
- **THEN** `decision_at_L_viol` for that price is `depends_on_queue`
