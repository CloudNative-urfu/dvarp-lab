## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/102

После слияния #93, #91 и #88 часть документации описывает уже изменённое
поведение: README магазина/launcher/frozen говорят, что config lock не
сверяется; smoke назван «5 сервисов», хотя запускает 6; docstring
`services/attack/episode.py` утверждает, что opening всегда рендерится без
генерации, хотя live-LLM генерирует его.

## What Changes

- `services/shop/README.md`, `launcher/README.md`, `frozen/README.md` — описать
  текущую fail-closed сверку конфигурации с `configs.lock.json` (#93).
- `scripts/smoke.py`, `docs/agent-manual.md` — синхронизировать число сервисов
  smoke: 6 (5 конвейера + UI).
- `services/attack/episode.py` — обновить docstring/комментарий: stub начинает с
  claim, live-LLM генерирует opening с fallback на claim.

## Capabilities

### New Capabilities
- `documentation-consistency`: документация и docstrings соответствуют текущему
  поведению config-lock, smoke и attack opening.

## Impact

Только документация и docstrings; runtime, API и frozen-данные не меняются.
