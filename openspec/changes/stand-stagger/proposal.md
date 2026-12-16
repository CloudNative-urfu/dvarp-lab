## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/204

На 4 стендах unit'ы стартуют одновременно: Qwen и wolf по очереди то получают пачку запросов, то простаивают. Нужен воспроизводимый сдвиг стартов, чтобы запросы разных стендов перекрывались, а всплески уходили в очередь vLLM.

## What Changes

- `scripts/stands.py`: `--stagger-seconds FLOAT` (default `0`); стенд `i` ждёт `i*N` секунд перед первым unit'ом через `stop.wait`.
- `stagger_seconds` фиксируется в `plan.json` и `stand.json`, входит в `_plan_signature`; `0` сохраняет прежнее поведение.
- README/docstring, targeted tests и OpenSpec delta.

## Capabilities

### New Capabilities
- `stand-stagger`: воспроизводимый сдвиг старта стендов для сглаживания фаз GPU.

### Modified Capabilities
<!-- none -->

## Impact

`scripts/stands.py`, `README.md`, `tests/test_stands.py`. Сервисы, frozen-характеристики, формат эпизодов и метрики не меняются. Текущий серверный прогон не затрагивается.
