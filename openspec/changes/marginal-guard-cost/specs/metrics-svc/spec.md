## ADDED Requirements

### Requirement: Marginal guard cost and overlap
For `g_layered` metrics_svc SHALL publish, per each of the four layers, the marginal
cost ΔF_h^marg = F(g_layered) − F(g_layered_minus_h) (F — L* numerator against g0 at
base prices), standalone-loss ℓ_h = F of the single-layer configuration, κ_h =
ΔF_h^marg / ℓ_h (the output field is named `c_h`), and the У3 threshold
ΔF_h^marg / (w_A·dV), next to L* and without changing it.

#### Scenario: LOO pair present
- **WHEN** `g_layered`, `g_layered_minus_h`, the single-layer config and g0 have episodes
- **THEN** `marginal_cost[h]` equals the difference of their stored `break_even.numerator`
  and `kappa_h[h]` its ratio to the single-layer standalone-loss

#### Scenario: Incomplete data
- **WHEN** a LOO configuration has no episodes, or no single-layer config, or ℓ_h = 0
- **THEN** the layer is `missing_loo`, or κ_h is null; nothing is guessed
