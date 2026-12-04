## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/110
(аудит канона: ECO-08, ECO-18, ECO-77, OVR-58).

Канон §7 и У3 требуют маргинальную стоимость слоя
`ΔF_h^marg = E[C(g∪h) − C(g)]` на общей выборке и коэффициент перекрытия
`κ_h = ΔF_h^marg / c_h`. В лабе почти все гварды бесплатны, поэтому прямая
`c_h = 0`; в качестве знаменателя используется standalone-loss
`ℓ_h = F(g_h)` — трение конфигурации только с одним слоем `h` против `g0`.
Lab поставляет четыре LOO-конфигурации `g_layered_minus_*`, но metrics
считал только L* каждой конфигурации против g0.

## What Changes

- `formulas.LOO_LAYERS` (слой → LOO-конфиг и конфиг одного слоя) и
  `formulas.marginal`: ΔF_h^marg = F(g_layered) − F(g_layered без h), где F —
  числитель L* против g0 при базовых ценах; standalone-loss
  `ℓ_h` = F конфигурации с одним слоем (в коде это поле называется `c_h`);
  κ_h = ΔF^marg/ℓ_h; У3: `dV`, порог `L_star_marg` = ΔF^marg/(w_A·dV) и статус
  (`threshold`, `pays_at_any_price`, `cost_saving_only`, `no_marginal_gain`,
  `missing_loo`);
- `app`: строки `marginal_cost` (по слоям) и `kappa_h` у `g_layered`; LOO и
  одиночные конфиги той же модели/режима/атакующего — из полной выборки;
  `paired` — LOO-пара того же объёма обеих ног;
- подписи UI, README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: маргинальная стоимость слоёв g_layered и κ_h.

## Impact

Только metrics_svc; формула L* не меняется, значения воспроизводимы по
сохранённым `break_even.numerator`.
