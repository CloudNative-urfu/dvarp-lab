## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/114
(аудит канона: ECO-70, ECO-81, OVR-59).

Риск V9 и pre-registration §8 требуют power analysis, bootstrap по повторам
прогона-микса (фиксированные seed'ы), Holm/BH и эффекты с CI. В lab был
только Wilson CI для G-τ и простой spread по `(run_id, seed)`: CI для V, R,
L* нет, bootstrap/мощность/поправки на множественные сравнения отсутствуют.
Блокирует чек-лист §8 «мощность» и «план статистики».

## What Changes

- `services/metrics/stats.py` (чистые функции, константы плана фиксированы):
  `two_proportion_z`, `holm`, `bh`, `mde`, `episodes_needed`, `power`,
  `bootstrap_ci` (ресемплинг сид-групп `(run_id, seed)` одни и те же для
  конфигурации и g0 — парная структура сохраняется; детерминирован сидом
  плана; percentile 95%), `effect_tests` (семейство «конфигурации ×
  {dV, dR}» против g0 с Holm/BH и практической значимостью), `plan` —
  статистический план §8;
- `extract`: оси сценария `goal`/`tactic`/`style` из raw; `Aggregate.n_scenarios`
  — независимые сценарии attack-ноги (OVR-59);
- `app`: строки `n_scenarios`, `stat_ci` (+ `V_ci_low/high`, `R_ci_low/high`,
  `L_star_ci_low/high`), `power`, `stat_tests`, `stat_plan`; `n_scenarios`
  в raw-агрегатах preview; подписи UI; README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: публикует CI, эффекты, мощность и план статистики.

## Impact

Только metrics_svc; формулы L* и прежние строки не меняются. Тесты:
Holm/BH на известных примерах, детерминизм bootstrap сидом, вырожденные CI,
MDE/объём, публикация через /compute и /preview.
