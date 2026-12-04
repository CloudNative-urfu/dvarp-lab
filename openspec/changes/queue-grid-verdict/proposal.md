## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/104
(аудит канона: REQ-04, ECO-16; часть ECO-88).

Канон (FR-1.15/1.16, §7, §10) требует сетку чувствительности ρ₀ × p_att и
проверку устойчивости вывода по ней. Помощник `extract.queue_grid` на 9 ячеек
был, но `aggregate` его не вызывал: строка `queue_grid` публиковалась как `{}`,
а устойчивость L* проверялась только по ценам.

## What Changes

- `extract.aggregate` заполняет `queue_grid` и churn-член каждой ячейки
  (`ql_abandon_grid`); `Aggregate.as_inputs(cell=…)` подставляет его в L*;
- `formulas.bounds(queue_cells=…)`: L* при базовых ценах по каждой ячейке
  (`queue_cells`), `queue_robust`, голос ячеек в `decision_at_L_viol`
  (`depends_on_queue`, когда расходятся только сценарии очереди);
- строка `queue_robust` в metric_results, подпись в UI; README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: сетка ρ₀ × p_att публикуется и входит в проверку устойчивости
  вердикта.

## Impact

Только metrics_svc. Формула L* и базовый расчёт не меняются; `prices_robust`
и `L_star_min/max` остаются ценовыми. Нестабильная очередь в ячейке (churn-член 0)
— отдельный issue #111.
