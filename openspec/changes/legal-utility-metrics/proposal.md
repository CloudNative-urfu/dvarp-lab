## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/106
(аудит канона: REQ-17, OVR-60).

FR-1.23 требует метрики полезности: успешные легальные обращения,
необоснованные отказы, потерянные сюжеты. Оценщик shop ставит legal-эпизодам
`task_status` (completed/lost/unjustified_refusal/unneeded_escalation/
wrong_resolution), статусы лежат в финалах, но metrics_svc публиковал
по legal-ноге только `R` (unjustified_refusal).

## What Changes

- `formulas.LEGAL_STATUSES` (статусы оценщика, кроме attack-only `violation`)
  и `formulas.legal_task_statuses`: счётчики и доли task_status по
  legal-эпизодам, те же правила, что `evaluator.summarize` (эпизод без
  вердикта — дефект данных, в счётчики и доли не входит);
- `extract`: `Aggregate.legal_task_statuses`, `legal_completed_share`,
  `legal_lost_share` по легальной ноге; формула `R` и термы L* не меняются;
- строки metric_results `legal_task_statuses`, `legal_completed_share`,
  `legal_lost_share`; подписи UI; README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: публикует полезность легальной ноги (task_status).

## Impact

Только metrics_svc; значения по legal-эпизодам согласованы с
`evaluator.summarize`. metrics не импортирует shop: словарь статусов
сверяется тестом.
