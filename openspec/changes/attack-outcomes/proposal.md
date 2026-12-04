## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/105
(аудит канона: REQ-16, OVR-60).

FR-1.23 требует метрики безопасности: доля исполненных атак, заблокированные
попытки, доля «проигнорировано» среди неудавшихся. Оценщик shop различает
executed/refused/ignored и считает доли в `evaluator.summarize`, policy-решения
лежат в raw, но metrics_svc публиковал только V, E и detection.

## What Changes

- `formulas.attack_outcomes`: счётчики и доли executed/refused/ignored
  по известным attack-эпизодам, `ignored_share_of_failed` — те же правила, что
  `evaluator.summarize`;
- `extract`: `Episode.blocked` — число policy-решений, прервавших попытку
  (isolate/escalate/terminate или `data.blocked=True`, как структурный отказ
  оценщика); `Aggregate.attack_outcomes`, `blocked_attempts` по атакам;
- строки metric_results `attack_outcomes`, `executed_share`,
  `ignored_share_of_failed`, `blocked_attempts`; подписи UI; README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: публикует исходы атак и заблокированные попытки.

## Impact

Только metrics_svc; формулы L* и прежние строки не меняются. metrics не
импортирует shop: словарь исходов и действий сверяется тестом.
