## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/129
(остаток DES-31 после #113/#127).

Хеш-цепочка не может обнаружить обрезку хвоста без внешней точки доверия.
Это документированное ограничение, но канон требует fail-closed и для него,
если внешний пин задан.

## What Changes

- `Chain.head()` — последний hash (или GENESIS).
- metrics читает `LAB_CHAIN_PIN` (literal hash или путь к файлу) и сравнивает с
  head цепочки; расхождение — дефект, `/compute` и `/preview` возвращают 409.
- тест на обрезку хвоста при заданном пине; без пина ограничение сохраняется.
- README metrics и agent-manual.

## Capabilities

### Modified Capabilities
- `metrics-svc`: поддерживает внешний пин головы цепочки.

## Impact

Только metrics_svc и lab.chain; без `LAB_CHAIN_PIN` поведение не меняется.
