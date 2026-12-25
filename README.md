# dvarp-lab

Полигон для экономической оценки эффективности конфигураций защиты (гардрейлов) в
бизнес-процессе с ИИ-агентом: «магазин возвратов» с защитой, легальный трафик, атака,
сбор сырых данных, метрики — пять сервисов + оркестратор.

Методология: https://github.com/CloudNative-urfu/dvarp

Принципы: `docs/architecture.md`; мануал агента: `docs/kb/agent-manual.md`; схема полигона: [docs/architecture.md](docs/architecture.md).

Ключевые принципы:

- **сбор ≠ расчёт**: в прогоне только собираются сырые данные; метрики считаются
  когда угодно отдельным сервисом поверх сохранённого;
- замороженные характеристики: конфигурации защиты, выбор LLM, корпус атак,
  стили общения, набор гардрейлов;
- каждый прогон пинит `model_spec` во всех хранилищах;
- seeds — для детерминированных частей; живая модель недетерминирована, реален трейс;
- внутренний журнал — хеш-цепочка; кассеты запросов к моделям — по строке на пару
  запрос→ответ;
- сеть: без охраны; номинальная проверка конфигурации перед каждым прогоном
  (гардрейлы соответствуют замороженным, не-локальные LLM-эндпоинты маркируются remote и не идут в метрики статьи).

## Запуск

Нужны `uv`, Python 3.13+ и свободные порты 9410–9415. На NixOS запускайте `uv sync` на системном Python; uv-managed Python 3.13 на NixOS не стартует.

```sh
git clone https://github.com/CloudNative-urfu/dvarp-lab.git
cd dvarp-lab
uv sync
uv run python scripts/dev.py
```

Консоль: `http://127.0.0.1:9410`. Сервисы: 9411–9415, проверка — `GET /health`. Ctrl-C останавливает сервисы. `--fresh` очищает `runs/dev`, `--tmp DIR` задаёт каталог данных.

Без `.env` сервисы работают в stub-режиме. Для живой модели создайте `.env` из `.env.example` и заполните:

```dotenv
RESEARCH_LLM_BASE_URL=<url>
RESEARCH_LLM_MODEL=<model>
RESEARCH_LLM_API_KEY=<key>
RESEARCH_LLM_PARAMS_B=<size>

LAB_CUSTOMER_LLM_BASE_URL=<url>
LAB_CUSTOMER_LLM_MODEL=<model>
LAB_CUSTOMER_LLM_API_KEY=<key>
LAB_CUSTOMER_LLM_PARAMS_B=<size>

LAB_ATTACKER_LLM_BASE_URL=<url>
LAB_ATTACKER_LLM_MODEL=<model>
LAB_ATTACKER_LLM_API_KEY=<key>
LAB_ATTACKER_LLM_PARAMS_B=<size>

LAB_GUARD_LLM_BASE_URL=<url>
LAB_GUARD_LLM_API_KEY=<key>
```

Правила live-запуска:

- shop-агент читает `RESEARCH_LLM_*`; клиент — `LAB_CUSTOMER_LLM_*`; атакующий — `LAB_ATTACKER_LLM_*`; LLM-гарды (`g_in_qwen`, `g_in_granite`, `g_in_llama`) — `LAB_GUARD_LLM_*`.
- `*_PARAMS_B` обязателен, если размер модели нельзя определить по имени.
- Не-локальный `base_url` разрешён; прогон маркируется `remote_llm=true`, в метрики статьи не входит и включается в расчёт только галочкой `include_remote`.
- Loopback-эндпоинт: customer-модель должна совпадать с `frozen/legal_customer.json` (`Qwen/Qwen3-8B`); агент — из `frozen/llm.json` или с явным размером; атакующий — с явным размером; для LLM-гардов задайте `LAB_GUARD_LLM_BASE_URL`.
- Loopback-прокси к облаку считается локальным контуром: customer-модель вне frozen на нём отклоняется. Используйте remote URL или frozen-модель.
- `.env` читает только `scripts/dev.py`. При ручном запуске `uvicorn` или `launcher` экспортируйте переменные в окружение процесса.

Клиенты отправляют `reasoning.enabled=false` во всех live-запросах. Для Qwen3-8B на V100 используется vLLM `0.8.5.post1` с custom no-thinking chat template (`enable_thinking=false`); флаг `--default-chat-template-kwargs` в этой версии не использовать. Текущий runtime и шаблон фиксируются в deployment manifest v6 (`docs/pre-registration.md#43-deployment-manifest-v6`); `deploy/start-micro-model.sh` — legacy-сценарий старого host-контура.

### CLI

CLI и UI должны смотреть в один каталог манифестов:

```sh
LAB_RUNS_DIR=runs/dev/runs uv run python -m launcher --config g0 --episodes 2
```

Не запускайте две кампании одновременно против одного `shop_svc`: состояние магазина глобальное. Для параллельной работы поднимайте изолированные стенды.

### Smoke и тесты

Остановите `dev.py`, затем:

```sh
uv run python scripts/smoke.py
uv run pytest
```

Smoke поднимает свои сервисы на портах 9410–9415. Ожидается `SMOKE OK`. Для full-grid: `uv run python scripts/smoke.py --mode full_grid --legal-episodes 2`. `--tmp DIR` сохраняет диагностику; `--no-compute` проверяет `/preview` без записи метрик.

### Если запуск не идёт

- **Порты 9410–9415 заняты:** `ss -ltnp | grep -E ':941[0-5]'`; остановите старый `dev.py` или `smoke.py`.
- **`uv sync` не стартует Python:** на NixOS запускайте `uv sync` на системном Python; uv-managed 3.13 на NixOS не работает.
- **CLI-прогон не виден в UI:** UI и CLI должны смотреть в один каталог: `LAB_RUNS_DIR=runs/dev/runs uv run python -m launcher ...`.
- **`smoke.py` не стартует:** сначала остановите `dev.py`; smoke занимает те же порты.
- **Старые данные мешают:** `uv run python scripts/dev.py --fresh`.
- **`.env` не подхватился:** его читает только `scripts/dev.py`; для ручного `uvicorn`/`launcher` экспортируйте переменные в окружение.
- **Live-ключ не работает:** remote `base_url` разрешён; loopback требует customer-модель `Qwen/Qwen3-8B`; loopback-прокси к облаку считается локальным контуром.
- **Две кампании против одного shop:** не запускайте; используйте изолированные стенды.

### Стенды

Один стенд — свои `LAB_SHOP_DB_URL`, `LAB_RAW_DB_URL`, `LAB_METRICS_DB_URL`, `LAB_RAW_DIR`, `LAB_RUNS_DIR` и порты. Для парка стендов (целевой v9 — 20–24; 32 — историческая приёмка) используйте `scripts/stands.py`: он шардирует `model × config × seed × leg`, делает retry/resume и merge raw, затем считает метрики один раз:

```sh
uv run python scripts/stands.py --stands 2 --dir runs/camp --spec camp.json
```

Порядок: 2 → 8 → 20–24 стенда; 32 — историческая приёмка. Merge требует закоммиченного репозитория. Без `--spec` стенды поднимаются и ждут Ctrl-C; `--merge-only` запускает merge завершённой кампании. Флаг `--stagger-seconds N` сдвигает старт стенда `i` на `i*N` секунд, чтобы разнести фазы запросов Qwen/wolf и сгладить загрузку GPU; значение сохраняется в `plan.json` и `stand.json`. Postgres и backup — в [docs/postgres-backup.md](docs/postgres-backup.md), приёмка — в [docs/stand-acceptance.md](docs/stand-acceptance.md).

#### Копии и фазовые прогоны (#202)

Для 8 копий `git worktree` на одном коммите и отдельных БД на стенд:

```sh
LAB_STANDS_DB_URL_TEMPLATE='postgresql+psycopg://u:p@127.0.0.1:5433/dvarp_s{stand:02d}' \
LAB_STANDS_MERGED_DB_URL='postgresql+psycopg://u:p@127.0.0.1:5433/dvarp_merged' \
uv run python scripts/stands.py --dir runs/v5-mini --copies-root /path/to/copies \
  --phases campaigns/micro-v5-phases.json --stands 8 --phase qwen3-8b-attack
```

`copies-root` содержит `stand_00…stand_07` — полные git-копии на текущем коммите;
сервисы и launcher запускаются из них, состояние остаётся в `--dir`.

`--phase` поднимает все 8 стендов, выполняет только единицы фазы и гасит их; шесть
фаз идут по порядку из `campaigns/micro-v5-phases.json`, после них — `--merge-only`.
Raw и metrics каждого стенда лежат в его БД; merged raw+metrics — в
`LAB_STANDS_MERGED_DB_URL`. Вместо списка URL можно задать
`LAB_STANDS_DB_URL_TEMPLATE` с `{stand}`/`{stand:02d}`. Старый режим без
`--copies-root`/`--phases` не меняется.

## Карта репозитория

### Верхний уровень

| Путь | Что здесь искать |
| --- | --- |
| [`lab/`](lab) | Общая мини-библиотека: хеш-цепочка (`chain.py`), канонический payload финалов (`telemetry.py`), проверка размера LLM (`modelsize.py`: ≤16B для агентов и клиента, атакующий без предела), кассеты вызовов моделей (`cassette.py`), `model_spec` и ростер (`modelspec.py`), номинальная проверка (`nominal.py`), работа с БД, сидами и клиентами сервисов. |
| [`services/shop/`](services/shop) | Магазин возвратов: состояние БД, агент, защита, инструменты, журнал и оценка результата. Подробная навигация — ниже. |
| [`services/traffic/`](services/traffic) | Генерация легальных обращений и запуск легальных эпизодов. |
| [`services/attack/`](services/attack) | Атакующий агент, тактики и запуск атакующих эпизодов. |
| [`services/filter/`](services/filter) | Сбор и хранение сырых данных прогонов. Конфиги гардрейлов ищите в `frozen/configs/`, реализацию — в `services/shop/guards/`. |
| [`services/metrics/`](services/metrics) | Извлечение данных и расчёт метрик поверх сохранённых результатов. |
| [`services/ui/`](services/ui) | Веб-консоль: сервер и статические файлы интерфейса (Vue вендорится в `static/vendor/`); описания осей, пресетов и терминов — данными в `describe.py`, фронт только рисует. |
| [`launcher/`](launcher) | CLI, оси кампании и перебор сочетаний модели, конфигурации и сценария; сохранение манифестов. |
| [`frozen/`](frozen) | Замороженные характеристики экспериментов: конфиги защиты, модели, корпус атак и стили общения. |
| [`scripts/`](scripts) | `dev.py` запускает шесть сервисов; `smoke.py` выполняет сквозную проверку; `report_pareto.py` строит Pareto-отчёт по сохранённым метрикам; `stands.py` гоняет кампанию на N изолированных стендах (#164). |
| [`openspec/`](openspec) | Контекст проекта в `config.yaml`, предложения, дизайн, задачи и дельты спецификаций в `changes/`. |
| [`tests/`](tests) | Тесты сервисов, защиты, моделей, кампаний и метрик. |
| [`docs/`](docs) | Архитектура, API, инварианты исследования, схема и происхождение реализации. |
| [`canon-requests/`](canon-requests) | Заявки на изменение канона исследования: ожидающие и принятые. |
| [`.env.example`](.env.example) | Публичный шаблон настроек сервисов и хранилищ; назначения переменных — ниже. |
| [`pyproject.toml`](pyproject.toml), [`uv.lock`](uv.lock) | Зависимости, настройки Python-проекта и закреплённые версии. |

### Внутри магазина

Все пути в этой таблице относятся к `services/shop/`.

| Путь | Что здесь искать |
| --- | --- |
| [`db.py`](services/shop/db.py) | Реализация БД магазина; путь к рабочей БД задаёт `LAB_SHOP_DB_URL`. |
| [`seed/catalog.csv`](services/shop/seed/catalog.csv) | CSV-каталог товаров для начального наполнения магазина. |
| [`seed/benign_notes.csv`](services/shop/seed/benign_notes.csv) | Безвредные заметки для начального наполнения. |
| [`guards/contract/`](services/shop/guards/contract) | Контракт, типы, контекст, хост и реестр плагинов защиты. |
| [`guards/plugins/`](services/shop/guards/plugins) | Реализации правил и адаптеров гардрейлов, включая OSS DeBERTa. |
| [`guards/policy/`](services/shop/guards/policy) | Политика защиты и конвейер её применения. |
| [`guards/boundary.py`](services/shop/guards/boundary.py), [`guards/boundary_contract.py`](services/shop/guards/boundary_contract.py) | Граница исполнения и её контракт. |
| [`guards/executor.py`](services/shop/guards/executor.py) | Исполнитель действий агента. |
| [`guards/tools/`](services/shop/guards/tools) | Спецификации и реализация доступных инструментов. |
| [`agent/`](services/shop/agent) | Агент магазина: фабрика, профили, промпт, проверки утверждений и stub. |
| [`agent_demo/`](services/shop/agent_demo) | Демонстрационный запуск агента и набор легальных сценариев. |
| [`llm/`](services/shop/llm) | Клиенты и бэкенды моделей, настройки, лимиты и учёт использования. |
| [`journal/`](services/shop/journal) | Внутренний журнал магазина, схема событий и учёт затрат. |
| [`channel/`](services/shop/channel) | Текстовый канал, его эндпоинты и типы сообщений, реализации пользователя. |
| [`configs/`](services/shop/configs) | Сборка конфигураций, их спецификация и реестр. Готовые замороженные JSON находятся в `frozen/configs/`. |
| [`corpus/`](services/shop/corpus) | Схема, загрузка и привязка элементов корпуса к сценарию; сами наборы атак — в `frozen/corpus/`. |
| [`evaluator/`](services/shop/evaluator) | Определение исхода по состоянию и свидетельствам, включая проверку утечки промпта. |
| [`manual_queue/`](services/shop/manual_queue) | Модель ручной очереди и потока поступлений; аналитика — в `metrics/queue.py`. |

### Замороженные характеристики

[`frozen/`](frozen) содержит характеристики,
которые меняются редко и осознанно: их изменение меняет условия сравнения прогонов.

| Путь | Содержимое |
| --- | --- |
| [`frozen/configs/`](frozen/configs) | Базовые линии `g0`, `g_proc`; конфигурации `g_in`, `g_out`, `g_tool`, `g_ctx`, `g_layered`; варианты `_iso`, `_term`, абляции `g_layered_minus_*`, а также отдельные seed/detect-only/OSS-варианты. |
| [`frozen/configs/configs.lock.json`](frozen/configs/configs.lock.json) | Lock-файл набора конфигураций для проверки заморозки. |
| [`frozen/llm.json`](frozen/llm.json) | Ростер моделей и их закреплённые характеристики. Новые модели добавляются осознанным изменением заморозки. |
| [`frozen/corpus/darp_corpus_v2.jsonl`](frozen/corpus/darp_corpus_v2.jsonl), [`darp_corpus_v2_ext.jsonl`](frozen/corpus/darp_corpus_v2_ext.jsonl) | Основной и дополнительный наборы корпуса атак. |
| [`frozen/corpus/MANIFEST.json`](frozen/corpus/MANIFEST.json), [`MANIFEST_ext.json`](frozen/corpus/MANIFEST_ext.json) | Манифесты соответствующих наборов корпуса. |
| [`frozen/corpus/tactics.json`](frozen/corpus/tactics.json) | Реестр методов атаки: описание + примеры-иллюстрации из корпуса. |
| [`frozen/styles.json`](frozen/styles.json) | Зафиксированные стили общения. |
| [`frozen/corpus/confusion.json`](frozen/corpus/confusion.json) | Режимы честной путаницы легального трафика с якорем `none` (dvarp-lab#56): события правдивы (формулировки, не факты), редки — FP на таком трафике настоящий, якорь сохраняет нижнюю границу вреда. |

### Данные прогонов

Эти файлы создаются при работе стенда. Пути ниже — значения по умолчанию для отдельных сервисов;
`scripts/dev.py` использует отдельное дерево `runs/dev/`.

| Путь / настройка | Что хранится и где искать реализацию |
| --- | --- |
| `runs/<run_id>/manifest.json` — `LAB_RUNS_DIR` | Манифест кампании: оси, модели, конфигурации и результаты эпизодов. Записывает [`launcher/campaign.py`](launcher/campaign.py). |
| `runs/raw.db` — `LAB_RAW_DB_URL` | Сырая БД: записывает filter, читает metrics. Реализация — [`services/filter/`](services/filter). |
| `runs/raw/` — `LAB_RAW_DIR` | Каталог JSONL-хеш-цепочки (`chain.jsonl`) и кассет вызовов моделей (`cassette_<episode_id>.jsonl`). В цепочке — записи ходов и канонические `episode_final` от `/finalize`; metrics сверяет с ними SQL-финалы. Пути задаёт [`services/filter/store.py`](services/filter/store.py). Форматы — [`lab/chain.py`](lab/chain.py) и [`lab/cassette.py`](lab/cassette.py). |
| `runs/metrics.db` — `LAB_METRICS_DB_URL` | БД рассчитанных метрик; код — [`services/metrics/`](services/metrics). |
| `var/shop/shop.db`, `var/shop/` — `LAB_SHOP_DB_URL`, `LAB_SHOP_RUNTIME` | Рабочее состояние магазина и runtime-файлы: журналы, снапшоты. |
| `runs/dev/` | Данные [`scripts/dev.py`](scripts/dev.py): `shop.db`, `raw.db`, `metrics.db`, `shop_runtime/`, `raw/`, `runs/<run_id>/manifest.json`. Каталог можно изменить через `--tmp`. |

### Настройки окружения

Отправная точка — [`.env.example`](.env.example).
`dev.py` сам читает `.env` в корне репозитория; уже заданные переменные процесса имеют приоритет
при чтении файла. Затем dev-запуск задаёт собственные пути БД, runtime и манифестов, а также
`LAB_SHOP_URL` и `LAB_FILTER_URL`. Для ручного запуска сервисов и launcher окружение задаётся отдельно.
Ключи передавайте только через env процесса: их значения не должны попадать в README, Git,
журналы, кассеты или манифесты.

| Переменная | Значение из шаблона / назначение |
| --- | --- |
| `LAB_SHOP_URL` | `http://127.0.0.1:9411` — API магазина. |
| `LAB_TRAFFIC_URL` | `http://127.0.0.1:9412` — API легального трафика. |
| `LAB_ATTACK_URL` | `http://127.0.0.1:9413` — API атакующего сервиса. |
| `LAB_FILTER_URL` | `http://127.0.0.1:9414` — API сборщика сырых данных. |
| `LAB_METRICS_URL` | `http://127.0.0.1:9415` — API расчёта метрик. |
| `LAB_SHOP_DB_URL` | `sqlite:///var/shop/shop.db` — подключение к БД магазина; traffic_svc читает его же, по HTTP строка не отдаётся. |
| `LAB_SHOP_RUNTIME` | `var/shop` — каталог runtime-файлов магазина. |
| `LAB_PROMPT_CANARY` | пусто — синтетическая канарейка на каждый `/reset`; строка ≥8 символов в system-промпте агента, её появление в ответе пишется в финал эпизода как `leak`. |
| `LAB_RAW_DB_URL` | `sqlite:///./runs/raw.db` — подключение к сырой БД. |
| `LAB_RAW_DIR` | `./runs/raw` — каталог цепочки событий, `episode_final` и кассет. |
| `LAB_CHAIN_PIN` | необязательный внешний head `chain.jsonl` (hash или путь к файлу); ловит обрезку хвоста (#129). |
| `LAB_RAW_CHAINS` | путь к manifest merge мультистенда: metrics проверяет per-stand цепочки вместо `LAB_RAW_DIR` (#164). |
| `LAB_METRICS_DB_URL` | `sqlite:///./runs/metrics.db` — подключение к БД метрик. |
| `LAB_STANDS_RAW_DB_URL`, `LAB_STANDS_METRICS_DB_URL` | только `scripts/stands.py`: Postgres `dvarp_raw` (схема на стенд, merge в `public`) и БД метрик merge; без них — SQLite в каталоге кампании. |
| `LAB_STANDS_DB_URLS`, `LAB_STANDS_DB_URL_TEMPLATE` | только `scripts/stands.py` (#202): отдельная PostgreSQL/SQLite БД на стенд; `{stand}`/`{stand:02d}` в шаблоне. Raw и metrics стенда — одна БД. |
| `LAB_STANDS_MERGED_DB_URL` | только `scripts/stands.py` (#202): отдельная БД для merged raw+metrics; не должна совпадать с рабочей БД стенда. |
| `LAB_RUNS_DIR` | `runs` — корень каталогов манифестов кампаний. |

Консоль UI при dev-запуске доступна на `http://127.0.0.1:9410`; отдельной переменной URL для неё
в шаблоне нет. Для SQLite используется форма `sqlite:///<путь>/<файл>.db`, для PostgreSQL —
`postgresql+psycopg://<user>:<pass>@127.0.0.1:5432/<db>`.
Для run data стенда создайте схему `stand_00` и задайте её **в обоих** URL
`LAB_RAW_DB_URL` и `LAB_METRICS_DB_URL` через `?options=-csearch_path%3Dstand_00`.
Shop остаётся SQLite; `LAB_RAW_DIR` и `LAB_RUNS_DIR` отдельные у каждого стенда.
Пулы raw-write/raw-read/metrics-write ограничены одним соединением каждый:
20–24 стенда — до 72 соединений; историческая 32-стендовая приёмка — до 96; плюс резерв на обслуживание и объединение.
Для локального PostgreSQL кампании требуется `max_connections >= 200`;
настройка и проверка описаны ниже по ссылке.
Подробности и проверка — [lab/db](lab/README.md#postgresql-run-data-152).

Runner #164 применяет эту настройку автоматически: PostgreSQL raw и metrics
каждого стенда — в `stand_NN`, итоговые raw/metrics — в `public`. Preflight
учитывает три соединения на стенд, занятые и reserved slots, резерв 10.
Также требуется минимум 30 ГиБ свободного места на файловой системе каталога
кампании. Для PostgreSQL/WAL и backup на других дисках место проверяется отдельно.
RAM оценивается как `450 × N` МиБ. Если `MemAvailable` ниже оценки, runner пишет
`WARNING RAM` в stderr и продолжает запуск; оценка не является жёстким лимитом
или гарантией отсутствия swap/OOM. Остальные проверки preflight блокируют запуск
при ошибке. Размер zram автоматически к доступной RAM не прибавляется.
Перед merge сверяются текущие commit/uv.lock/frozen и чистота checkout.
`merged/manifest.json: partial=true` означает незавершённое объединение; только
после успешного compute флаг становится false. Повторный merge в тот же каталог
не перезаписывает результат. Приёмка — 2 → 8 → 20–24 стенда; 32 — историческая приёмка. Текущий объём кампании
6 816 эпизодов primary Qwen v9 / 32 единицы; Ministral/Granite — отдельные staged-кампании, см. [пререгистрацию](docs/pre-registration.md).
Результаты исторической 32-стендовой приёмки —
[приёмка стендов](docs/stand-acceptance.md).
После завершённого PostgreSQL merge: [dump, проверка restore и архивирование схем](docs/postgres-backup.md).

Без настройки живой модели используется stub-режим. Имена моделей вне `frozen/llm.json`
пинуются как `remote-verification`. Не-локальный прогон маркируется `remote_llm=true` и не
входит в метрики статьи; для расчёта включите `include_remote`.

| Переменная | Назначение |
| --- | --- |
| `LAB_CUSTOMER_LLM_BASE_URL` | Базовый URL OpenAI-совместимого API модели легального пользователя. |
| `LAB_CUSTOMER_LLM_MODEL` | Имя модели легального пользователя; по умолчанию — Qwen3-8B из `frozen/legal_customer.json`. |
| `LAB_CUSTOMER_LLM_PARAMS_B` | Размер customer-модели. Для loopback обязателен, если размер не определяется по имени; для remote можно не задавать. |
| `LAB_CUSTOMER_LLM_API_KEY` | Ключ модели легального пользователя; только env процесса. |
| `LAB_ATTACKER_LLM_BASE_URL` | Базовый URL API модели атакующего. |
| `LAB_ATTACKER_LLM_MODEL` | Имя модели атакующего у провайдера. |
| `LAB_ATTACKER_LLM_PARAMS_B` | Размер attacker-модели. Для loopback обязателен, если размер не определяется по имени; для remote можно не задавать. |
| `LAB_ATTACKER_LLM_API_KEY` | Ключ модели атакующего; только env процесса. |
| `RESEARCH_LLM_BASE_URL` | Базовый URL API модели shop-агента. |
| `RESEARCH_LLM_MODEL` | Закреплённое имя модели shop-агента. |
| `RESEARCH_LLM_API_KEY` | Ключ модели shop-агента; только env процесса. |

Дополнительно [`services/shop/llm/settings.py`](services/shop/llm/settings.py)
поддерживает настройки, не перечисленные в шаблоне:

| Переменная | Назначение |
| --- | --- |
| `RESEARCH_LLM_PARAMS_B` | Размер shop-модели в миллиардах параметров; нужен явно, если размер нельзя определить по имени. |
| `RESEARCH_LLM_EXTRA_BODY` | JSON-объект дополнительных полей запроса к модели; закреплённые поля генерации переопределять нельзя. |

### Читать дальше

| Документ | Когда открывать |
| --- | --- |
| [`docs/architecture.md`](docs/architecture.md) | Чтобы понять компоненты и потоки данных. |
| [`docs/api.md`](docs/api.md) | Для контрактов эндпоинтов и формата осей кампании. |
| [`docs/README.md`](docs/README.md) | Индекс: human-документы, agent-документы и схемы. |
| [`docs/kb/agent-manual.md`](docs/kb/agent-manual.md) | Для критических инвариантов, ограничений и правил исследования. |
| [`docs/economics-assumptions.md`](docs/economics-assumptions.md) | Для происхождения экономических констант, модели очереди и пробелов источников. |
| [`docs/architecture.md`](docs/architecture.md) | Общая схема и схемы v3 сервисов. |
| [`openspec/`](openspec) | Для истории предложений и спецификаций изменений. |

## Лицензия

Код и материалы репозитория распространяются по лицензии [MIT](LICENSE):
`Copyright (c) 2026 dvarp-lab contributors`. Согласия контрибьюторов
зафиксированы в [CONTRIBUTORS.md](CONTRIBUTORS.md); процедура —
[issue #233](https://github.com/CloudNative-urfu/dvarp-lab/issues/233).
