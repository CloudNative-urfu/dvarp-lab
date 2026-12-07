## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/143

Follow-up к #141: после dvarp#75 в активном каноне и frozen остались
high/medium-расхождения с `full_grid`, legal-only стилями и метриками lab.

## What Changes

- dvarp#76 выравнивает канон: 30 методов, legal-only стили, policy-only `E_L`,
  lab-пин `C_refuse`, оговорка `C_ep`, измеряемая `w_A`.
- `frozen/styles.json`, `frozen/corpus/tactics.json`, `frozen/economics.json`:
  только описательные metadata, без изменения значений.
- `frozen/README.md`: attack/legal оси и инвариант.
- `frozen/frozen.lock.json` перезаморожен.
- `canon-requests/accepted/005-remaining-residuals.md`.

## Capabilities

### Modified Capabilities
- `frozen-metadata`: описания осей и `w_A` соответствуют `full_grid`.

## Impact

Значения конфигов, корпуса, мира и `llm.json` не меняются. Меняются только
описательные строки frozen и lock; fingerprint `frozen/` ожидаемо меняется.
