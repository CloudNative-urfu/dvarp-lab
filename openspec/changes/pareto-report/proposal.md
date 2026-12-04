## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/109
(аудит канона: REQ-29, OVR-56).

NFR-2.14 требует аналитический отчёт с Pareto-фронтами, таблицей порогов L*
и списком неэффективных конфигураций. В lab есть только демо-карта
`scripts/demo_maps.py` (показ точек, без расчёта доминирования); report_cli
сознательно не переносили. Сравнение ограничивалось «каждая конфигурация
против g0» в break_even.

## What Changes

- `services/metrics/pareto.py` (чистый расчёт, без HTTP): оси фронта канона —
  «снижение нарушений» (V_g0 − V) × «стоимость на эпизод» (C_ep + C_guard);
  `dominates`/`pareto_front`, таблица порогов L* и список доминируемых
  конфигураций; критерий избыточности из docs/validity.md 3.4 (вклад в V
  нулевой, а R/E/C растут) отдельным списком;
- `points_from_rows`: строки `/metrics/{config}` (metric_results) → разрезы
  (canonical model_spec × mode) с эталоном g0; разрезы group_by_attacker
  пропускаются; нет g0 — разрез помечается, новых прогонов нет;
- отчётный CLI `scripts/report_pareto.py` (по образцу demo_maps.py):
  пишет `pareto_report.json` и `pareto_report.md`;
- тесты доминирования и отчёта по сохранённым результатам; README metrics.

## Capabilities

### Added Capabilities
- `pareto-report`: аналитический отчёт NFR-2.14 поверх сохранённых metric_results.

## Impact

Новый модуль и скрипт; service-код metrics_svc (app/extract/formulas) не
меняется. OVR-56 считается покрытым этим отчётом вместе с REQ-29.
