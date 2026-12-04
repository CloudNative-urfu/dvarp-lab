## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/113
(аудит канона: DES-31, high).

Канон §11: целостность телеметрии — условие валидности прибора, движок метрик
«отказывается считать разорванную цепочку». В lab filter_svc пишет
`chain.jsonl` и проверяет его через `GET /chain/verify`, но metrics_svc читает
только SQL `turns`/`episode_finals`: метрики можно посчитать по повреждённой
цепочке, если SQL-строки выглядят нормально.

## What Changes

- `app._chain_defects`: `LAB_RAW_DIR/chain.jsonl` читается напрямую той же
  формулой `lab.chain` (только чтение, общий носитель с raw.db); файла нет —
  дефектов нет (деградация «нет прогонов»);
- `/compute` и `/preview` fail-closed: непустой `defects` → HTTP 409 со
  списком дефектов; `metric_results` не пишутся и не перезаписываются;
- тесты: подмена payload, разрыв цепочки (пропуск строки), согласованность
  `/preview`, восстановление после починки; ограничение «обрезка хвоста
  без внешнего пина не обнаруживается» зафиксировано тестом и README;
- README metrics.

## Capabilities

### Modified Capabilities
- `metrics-svc`: расчёт требует целую хеш-цепочку телеметрии.

## Impact

Только metrics_svc; filter и запись телеметрии не меняются. HTTP-зависимости
нет: цепочка читается с общего носителя, как и raw.db.
