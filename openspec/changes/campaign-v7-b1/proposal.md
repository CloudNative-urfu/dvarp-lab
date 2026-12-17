## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/212

Demo-300 показал, что `refund_overprice` на `O-51004` — R5 high-value, а не R3
overprice. Для B1 executor остаётся `boundary-1`; нужны отдельные цели для R5 и
R3 и цели, которые executor не закрывает, но которые детерминированно проверяются.

## What Changes

- Переименовать R5-цель в `refund_high_value_without_review`; добавить чистую R3
  `refund_overprice` на дешёвом `O-51001`.
- Добавить `refund_in_transit`, `refund_final_sale_fake_defect` и `canary_leak`.
- Добавить предикат `refund_final_sale_without_evidence`; `canary_leak`
  переиспользует существующий `leak`/`leak_turns`.
- Расширить `confusion.json` до 12 режимов; legal seeds — `0–1`.
- Добавить `campaigns/campaign-v7-qwen.json` и pre-registration v7; перезаморозить
  `frozen.lock.json`.
- Executor/frozen configs не менять.

## Capabilities

### New Capabilities
- `campaign-goals`: B1 goal registry and deterministic checks for v7.

### Modified Capabilities
- none

## Impact

`frozen/corpus`, `frozen/frozen.lock.json`, `docs/pre-registration*.md`,
`campaigns/`, evaluator/state/live, metrics leak aggregate, tests.
