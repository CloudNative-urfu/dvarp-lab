## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/197

Пререгистрация v4 содержит жёсткую привязку к A100 80GB и устаревший
`1k-контроль`. Сервер кампании ещё уточняется; возможны замена моделей,
квантования и runtime после развёртывания. Нужна v5 с обобщённой формулировкой
сервера и фиксацией deployment manifest до 600-контроля.

## What Changes

- `docs/pre-registration.md` → v5: без A100/цен/аренды/института; «модели и
  стенды на одном сервере; inference loopback, без SSH»; deployment manifest
  фиксирует GPU/dtype/квантование/runtime/ревизии моделей; `1k-контроль` →
  `600-контроль`.
- `docs/pre-registration-plan.md` → v5: те же обобщения, удалить «резерв
  завершения аренды».
- `canon-requests/pending/008-campaign-v4-granite-7-turns.md`: убрать A100 из
  канон-заявки.
- Новый OpenSpec change `pre-registration-v5`; старые changes не переписываются.

## Capabilities

### New Capabilities
- `pre-registration-v5`: текущая версия протокола с обобщённым сервером,
  deployment manifest и 600-контролем.

### Modified Capabilities
<!-- none -->

## Impact

Только документы текущей кампании. Исторические A100/Selectel-отчёты остаются
как датированные свидетельства. `frozen/` и код не меняются.
