## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/208

Mini-прогон 84 показал ghost-группу: attack-recorder пишет свой `model_spec`
(wolf) в `turns`, metrics создаёт второй episode/model group без `episode_finals`
и с `V=0`. Тот же прогон показал `n_scenarios=0`: full_grid считает сценарий
только при наличии style, хотя стиль в attack full_grid отсутствует.

## What Changes

- `services/metrics/extract.py`: группировать turns по defender-модели; attacker
  rows — только metadata для `attacker_model`, `goal`, `tactic`, `style`,
  `remote_llm`.
- `n_scenarios`: `(goal, tactic)` + optional `style`; full_grid 7×3=21.
- Тесты на ghost-группу и full_grid n_scenarios; README metrics; OpenSpec delta.

## Capabilities

### New Capabilities
- `metrics-defender-grouping`: одна группа на defender-модель и корректный
  full-grid scenario count.

### Modified Capabilities
<!-- none -->

## Impact

`services/metrics/extract.py`, `services/metrics/README.md`, tests. Формат raw,
frozen и формулы L* не меняются.
