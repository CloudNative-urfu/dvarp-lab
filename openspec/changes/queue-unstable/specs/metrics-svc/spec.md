## ADDED Requirements

### Requirement: Saturated queue is inadmissible
When the analytic queue of a configuration is unstable (ρ ≥ 1), metrics_svc SHALL
give break-even status `queue_unstable` with no L* (lab and real frame) and
`pays_at` = False at any `L_viol`, instead of an L* computed with a zero churn
member; the same rule SHALL apply to every cell of the ρ₀ × p_att grid.

#### Scenario: Saturation
- **WHEN** every episode of a configuration escalates and the base queue saturates
- **THEN** `break_even_status` is `queue_unstable`, `L_star` is null and every
  `decision_at_L_viol` is false

#### Scenario: Unstable grid cell
- **WHEN** the base queue is stable but some grid cells are not
- **THEN** those cells are `queue_unstable`, `queue_robust` is false and the
  decision is `depends_on_queue`
