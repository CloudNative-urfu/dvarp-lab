## ADDED Requirements

### Requirement: Y2 case (i)-(iv) in break-even
`l_star` SHALL classify every non-reference comparison into a У2 case by the
pair (dV = V(g0) − V(g), F = L* numerator) and publish it as `case` inside
`break_even` (and per price bound in `bounds`). Cases (i)–(iii) keep the
current statuses. Case (iv) — dV ≤ 0 with F < 0 — SHALL yield the status
`pays_below_threshold` with the formal L* = F/(w_A·dV) > 0 and the condition
«pays only while L_viol < L*»; the edge dV = 0 with F < 0 SHALL yield
`pays_at_any_price` (ΔNet = −F ≥ 0 does not depend on L_viol, ECO-76).
`pays_at` SHALL follow the case direction (for (iv): `l_viol < L*`).

#### Scenario: Case iv published
- **WHEN** a configuration has more violations than g0 but a strictly lower
  cost numerator (F < 0)
- **THEN** `break_even.case` is `iv`, the status is `pays_below_threshold`,
  L* is positive, and `pays_at` is True below L* and False above

#### Scenario: Cases i-iii unchanged
- **WHEN** the comparison falls into cases (i), (ii) or (iii)
- **THEN** the statuses stay `threshold`, `pays_at_any_price`,
  `more_violations` / `no_safety_gain` as before

#### Scenario: Edge dV = 0 with negative F
- **WHEN** dV = 0 and F < 0
- **THEN** the case is `iv`, no L* is guessed, the status is
  `pays_at_any_price` and ΔNet is constant = −F
