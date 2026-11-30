# UI: запуск и чтение результатов

Консоль на порту 9410 вызывает launcher и API сервисов; метрики считает metrics_svc.
Контракты: [API](../../docs/api.md#ui_svc-порт-9410). Запуск из корня:
`uv run python scripts/dev.py`.

- [app.py](app.py): `/api/run`, `/api/probe`, прокси compute/preview, чтение метрик и диалогов.
- [describe.py](describe.py): оси, подписи и словарь; [static](static/) — отрисовка Vue.
- Собственной БД нет; манифесты читаются из `LAB_RUNS_DIR`, данные — через сервисные API.

## Разрез по атакующему (#86)

`/api/compute` и `/api/preview` передают `group_by_attacker` в metrics. Сохранённые
строки группируются по model_spec, mode, признаку разреза и полному attacker_model.
Общий расчёт, неизвестная модель и разные атакующие отображаются отдельно;
проверка числа атак относительно g0 использует тот же разрез.

Проверки: `uv run pytest -q tests/test_ui.py tests/test_attacker_model.py`.
