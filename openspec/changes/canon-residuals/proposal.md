## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/127
(остаточные расхождения после #112/#113/#114/#108).

Исходные issue закрыли acceptance, но канон шире: `episode_finals` не входили
в хеш-цепочку, отсутствие цепочки при непустой raw DB не считалось дефектом,
граница `F=0` в У2 расходилась с буквой канона, а статистический слой не
использовал полную выборку для точки L* и игнорировал `alpha`/`power`.

## What Changes

- filter `/finalize` дописывает канонический payload `episode_final` в
  `chain.jsonl`; metrics сверяет SQL-финалы с последними final-записями цепочки
  и отклоняет расчёт при расхождении;
- metrics считает отсутствие/пустоту `chain.jsonl` дефектом, если raw DB уже
  содержит turns (а не только деградацией «нет прогонов»);
- У2: `dV <= 0` и `F <= 0` относится к case (iv), включая `F=0`; для `F=0`
  `L*=0`, `pays_at` всегда False, `dV=0,F=0` сохраняет статус `no_safety_gain`;
- `stats.bootstrap_ci` публикует точку L* по полной выборке; `mde`/
  `episodes_needed` используют переданные `alpha`/`power`;
- `lab.modelsize.gate_endpoint` не гейтит remote из-за некорректного
  `*_PARAMS_B` (remote по-прежнему не входит в данные статьи);
- тесты, README filter/metrics и agent-manual обновлены.

## Capabilities

### Modified Capabilities
- `filter-svc`: финалы становятся частью append-only телеметрии.
- `metrics-svc`: chain-гейт покрывает финалы и отсутствующую цепочку; У2 и
  статистический слой уточнены.
- `nominal`: remote-эндпоинт не гейтится по размеру.

## Impact

Только filter_svc, metrics_svc и lab/modelsize; формат chain расширяется
payload'ом `episode_final`. Старые прогоны без final-записей в цепочке требуют
пересоздания/миграции, иначе metrics fail-closed — это осознанное ужесточение
целостности.
