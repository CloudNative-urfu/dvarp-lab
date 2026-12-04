## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/112
(аудит канона: ECO-17, ECO-37, ECO-76).

Канон У2 различает четыре случая по паре (dV = V(g0) − V(g), F — числитель
L*) и требует печатать случай и его следствие, а не одно число. Случай (iv):
`V(g0) ≤ V(g)` и `F ≤ 0` — L* формально положителен, но ΔNet убывает по
L_viol: конфигурация выгодна только при малых ценах. В lab при dV < 0 всегда
ставился `more_violations` (L* = None, pays = False), при dV = 0 —
`no_safety_gain`; случай (iv) не разбирался, поле `case` не публиковалось.

## What Changes

- `formulas.y2_case(dV, F)` — таксономия (i)–(iv); граница F = 0 отнесена к
  (iii) (формальный L* = 0: выгоды нет ни при какой цене — вердикт совпадает,
  прежние статусы сохранены, golden g_neg/g_same);
- `formulas.l_star`: `case` в результате; случай (iv) при dV < 0, F < 0 —
  статус `pays_below_threshold` с L* = F/(w_A·dV) > 0 и условием
  «выгодно при L_viol < L*»; edge (ECO-76) при dV = 0, F < 0 — порога нет,
  ΔNet = −F > 0 не зависит от L_viol → `pays_at_any_price` (pays = True);
  те же правила в `l_star_real`;
- `formulas.pays_at` — по направлению случая: (iv) — `l_viol < L*`,
  `pays_at_any_price` — всегда True (раньше сравнение с None);
- `formulas.bounds`: `case` и `pays` в результате и в границах цен; обратный
  порог (iv) не входит в `L_star_min`/`L_star_max`;
- app: `case: None` в заглушке break_even; подписи UI; README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: break-even публикует случай У2 и разбирает случай (iv).

## Impact

Статусы случаев i–iii сохранены (golden-тесты не менялись); новые поведение
и статус только для случая (iv). Тесты — все четыре случая У2, включая edge
dV = 0 и публикацию через API.
