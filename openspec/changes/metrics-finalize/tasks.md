# Tasks

## 1. Tasks

- [x] #86: регрессии двух атакующих, непересекающиеся ID и обе ноги в raw/финалах/Episode
- [x] #86: nullable миграция финалов, read-only чтение старой схемы, неизвестный пин
- [x] #86: group_by_attacker для preview/compute, сопоставимый reference и seed_spread
- [x] #86: независимое хранение общего/раздельного расчёта, идемпотентность, совместимость UI
- [x] #86: pytest 530 + 22 subtests; документация API и README границ модулей
- [x] #86: ruff check/format, node --check через Nix, OpenSpec 46/46, git diff --check
- [x] R86-01: ограничение новых длинных ID до VARCHAR(128), регрессия обеих ног/моделей/сидов сначала красная
- [x] R86-01: полный pytest 531 + 22 subtests, ruff check/format, OpenSpec 46/46, diff --check

- [x] pin Секция `queue.rho0_scenarios` в пине + валидация (base_rho в сетке)
- [x] formulas Базы цен из пина (`price_ranges`/`base_prices`/`bound_prices`)
- [x] grid `queue_grid` (9 ячеек) в `extract` + строка в `/metrics`
- [x] frame Фрейм A: `real_frame_terms` + `l_star_real`, строка `L_star_real`
  (3 сценария p_att); защита от вырожденных w_A/w_L
- [x] cleanup `services/shop/manual_queue/analytic.py` удалён; README,
  docstring'и `__init__`/`model.py` поправлены
- [x] tests пин-следование, сетка (9 ячеек), потерменное масштабирование,
  L*_real golden, порядок конфигураций неизменен
- [x] spec Дельта спеки (`specs/metrics-svc/spec.md`)

## 2. Validation

- [x] `uv run pytest` — 426 passed
- [x] `openspec validate --all` зелёный
- [x] ruff (check + format) зелёный
