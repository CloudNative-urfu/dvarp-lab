## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/111
(аудит канона: ECO-13; вместе с #104 — ECO-88, OVR-12).

Канон §7: при нагрузке выше пропускной способности очередь нестабильна и
конфигурация недопустима при любом `L_viol`. В lab при `queue_stable=false`
churn-член обнулялся, L* считался без него, и перегруженная очередь выглядела
дешевле, чем есть; статуса в break-even не было.

## What Changes

- `formulas.Inputs.queue_stable`; статус `queue_unstable` в `l_star` и
  `l_star_real` (L* = null), `pays_at` — False при любом `L_viol`;
- `Aggregate.as_inputs` передаёт устойчивость базового сценария или ячейки
  сетки ρ₀ × p_att — нестабильная ячейка голосует «не окупается» в
  `decision_at_L_viol` и снимает `queue_robust`;
- `queue_stable` и `queue_grid` остаются диагностическими строками;
  подпись статуса в UI, README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: насыщенная очередь — статус `queue_unstable` вместо L*.

## Impact

Только metrics_svc. Устойчивые конфигурации считаются как прежде. Строится
поверх #104 (сетка ячеек в вердикте).
