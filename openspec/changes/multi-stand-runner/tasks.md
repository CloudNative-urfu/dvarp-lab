# Tasks

## 1. Implementation

- [x] launcher full_grid: `legs`, `run_id`, `stand_id`, `resume` с `-rK` для прерванных попыток
- [x] `scripts/stands.py`: стенды, preflight, plan, retry/restart, merge, метрики
- [x] metrics: `LAB_RAW_CHAINS`
- [x] tests: `tests/test_stands.py`, `tests/test_metrics_chain.py`
- [x] docs: README, launcher/metrics README, api, agent-manual

## 2. Validation

- [x] targeted pytest
- [x] stub e2e: 2 стенда (SQLite и Postgres), 8 стендов (176 эпизодов), 32 стенда (запуск/останов)
- [x] kill сервиса стенда посреди единицы: перезапуск стенда, `-r2`, merge без прерванной попытки
- [x] Ctrl-C: стенды и launcher'ы гасятся, порты свободны; повторный запуск продолжает
- [x] Обновить тест плана кампании v2: 32 стенда, 20 064 эпизода, 360 единиц.
- [x] Подключить пулы #152 и PostgreSQL metrics на схему стенда; merged raw/metrics по умолчанию в public той же БД.
- [x] Проверять текущие commit, uv.lock, frozen и clean state перед merge.
- [x] Учесть занятые и зарезервированные соединения в PostgreSQL preflight.
- [x] Маркировать partial до копирования и снимать флаг только после успешных метрик.
- [x] Закрепить тестом Ctrl-C без spec: SystemExit(130), оба стенда остановлены; TypeError на 0787d78 не воспроизводится.
- [x] Повторить живую PostgreSQL stub-приёмку 2 → 8 → 24 → 32, сверить все поля merged raw и записать замеры RAM/CPU/PG clients в docs/stand-acceptance.md. Для 32 пользователь разрешил пропуск только RAM-гейта; стандартный preflight на этой машине не пройден.
- [x] По повторному ревью #165: дисковый preflight требует 30 ГиБ, граничный тест отказывает при нехватке одного байта.
- [x] Выполнить 32-стендовую stub-приёмку без RAM-override по согласованной владельцем политике предупреждения: af5e844, 128 эпизодов, полная сверка raw/цепочек успешна; замеры в docs/stand-acceptance.md.
- [x] Получить согласование ревьюера #165 на новую RAM-политику и результат приёмки.
- [x] По явному выбору владельца заменить жёсткий RAM-гейт предупреждением; проверить границу оценки и сохранение отказа по диску.
