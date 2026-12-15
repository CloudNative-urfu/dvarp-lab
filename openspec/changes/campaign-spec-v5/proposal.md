## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/199

Пререгистрация и план кампании — v5, а машинная спецификация осей всё ещё
называется `campaigns/campaign-v2.json`. Имя путает: файл описывает текущий
объём и оси, а не старую v2-кампанию.

## What Changes

- `campaigns/campaign-v2.json` → `campaigns/campaign-v5.json`.
- `docs/pre-registration.md` ссылается на `campaign-v5.json`.
- `tests/test_campaign_v2_spec.py` → `tests/test_campaign_v5_spec.py`, тесты v5.
- Старые openspec changes не переписываются.

## Capabilities

### New Capabilities
- `campaign-spec-v5`: текущая машинная спецификация осей и объёма кампании.

### Modified Capabilities
<!-- none -->

## Impact

Только имя и ссылки текущей спецификации. Содержимое осей и объём не меняются.
