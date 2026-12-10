# Launcher: кампании `paired` и `full_grid`

Launcher выполняет одну процедуру для CLI и UI: из осей строит ячейки, сбрасывает
мир, применяет защиту, запускает нужные ноги и сохраняет манифест.
`paired` — legacy-пара legal+attack на одном снимке; `full_grid` — независимые
attack/legal сетки без дублирования атаки по confusion.
Формат осей — [API](../docs/api.md#launcher-cli--модуль-кампании).

## Вход и выход

У модуля нет своего HTTP-сервера. `python -m launcher` преобразует аргументы в JSON-spec
либо читает `--spec`; UI вызывает ту же `run_campaign` напрямую
([__main__.py:16](__main__.py#L16), [UI app.py:91](../services/ui/app.py#L91)).

| Объект | Состав | Источник |
| --- | --- | --- |
| Оси перечислений | `configs`, `goals`, `styles`, `tactics`, `agent_models`, `attacker_models`; значения из frozen | [axes.py:19](axes.py#L19) |
| Числовые оси | `episodes`, `legal_episodes`, `seeds`, `legal_seeds`; point=N означает индексы 1…N | [axes.py:95](axes.py#L95) |
| Режимы | `all`, `point`, `set`, `range`, `all_limited`; числовой all запрещён | [axes.py:95](axes.py#L95) |
| Режим | `mode: paired|full_grid` (default `paired`) | [axes.py](axes.py) |
| Дополнения | budget, compute, include_remote, include_probe, confirm; `scenario_pairs` только для paired | [axes.py](axes.py), [campaign.py](campaign.py) |
| Стенд (#164, только full_grid) | `legs` (`attack`/`legal`), фиксированный `run_id`, `stand_id` в манифест, `resume`: эпизод с финалом в filter пропускается, прерванный (ходы без финала) идёт заново как `<id>-r2`…`-r9` с тем же сидом | [campaign.py](campaign.py), [scripts/stands.py](../scripts/stands.py) |
| Результат | Манифест кампании либо `needs_confirm` до запуска при превышении guard | [campaign.py:131](campaign.py#L131) |

`paired`: ячейка — `(config, goal, style, tactic, agent_model, attacker_model,
seed)`, `volume()` считает пары. `full_grid`: attack-ячейка — `(config, goal,
tactic, agent_model, attacker_model, seed)`, legal-ячейка — `(config, style,
confusion, agent_model, legal_seed)`. `legal_seeds` по умолчанию совпадает с
`seeds`; отдельная ось позволяет, например, 3 attack-сида и 10 legal-сидов.
Если `agent_models` или `attacker_models` не заданы, берётся первая модель
соответствующей роли из ростера; режим `all` нужно указать явно.
`volume()` возвращает число ячеек и суммарное число эпизодов; guard 1000
сравнивается с эпизодами.

## Порядок выполнения и идентификаторы

1. Проверка frozen-конфига и пин модели; неизвестное ростеру имя получает
   `revision=remote-verification`, `params_b=None` ([campaign.py:58](campaign.py#L58)).
2. На каждую ячейку `/reset` → `/configure` → `/snapshot`; пин мира каждой
   ячейки сверяется с первой ([campaign.py:194](campaign.py#L194)).
3. `paired`: legal → restore → attack → restore; обе ноги получают один style.
   `full_grid`: attack-ячейки и legal-ячейки идут независимо; attack не получает
   style/confusion, legal получает style/confusion. Restore — после каждого
   эпизода ([campaign.py](campaign.py)).
4. Сохранение манифеста; optional compute по каждому конфигу передаёт оба флага
   include_remote/include_probe ([campaign.py:291](campaign.py#L291)).

`paired` использует `run_id-L/A<i>-<scenario-signature>-s<seed>`; сигнатура —
goal/style/tactic/confusion. `full_grid` использует отдельные сигнатуры:
attack — goal/tactic, legal — style/confusion. `attacker_model` входит в ID
хешем. Старые paired-ID не переписываются.
ID длиннее 128 символов заменяется первыми 62 символами, `-h` и полным SHA256
исходного ID: обе ноги помещаются в PostgreSQL `VARCHAR(128)`. Короткие ID
сохраняют прежний формат; полные оси доступны в манифесте.

## Хранилище и поля манифеста

`LAB_RUNS_DIR/<run_id>/manifest.json` (по умолчанию `runs/`) записывается после
прохождения ячеек. run_id содержит конфиг/мультиконфиг, первый seed и время с
точностью до секунды; код не даёт глобальной гарантии уникальности между
одновременными запусками ([campaign.py:153](campaign.py#L153)).

До первой ячейки `pins.check()` сверяет `frozen/` с `frozen/frozen.lock.json`:
изменённый, добавленный или пропавший файл останавливает кампанию (fail-closed,
NFR-2.2, #107). Осознанная перезаморозка — `uv run python -c "from launcher import
pins; pins.write_lock()"` в коммите с issue ([pins.py](pins.py)).

| Поле | Назначение |
| --- | --- |
| `run_id`, `mode`, `remote_llm`, `budget`, `episodes`, `legal_episodes` | Идентификация, режим, remote-пин, бюджет и индексы эпизодов |
| `axes` | Разрешённые значения осей, `seeds`/`legal_seeds` и scenario_pairs |
| `world` | `name`, `dataset_hash` из `/reset`, сверяемые между ячейками |
| `frozen` | SHA-256 каждого файла `frozen/` (без README), общий `fingerprint` и хеш `frozen.lock.json` (#107) |
| `repo` | `commit` (git HEAD), `dirty` (незакоммиченные правки отслеживаемых файлов), `uv_lock_sha256` |
| `models` | `roster_sha256` (`llm.json`), `legal_customer_sha256` и `legal_customer` (`legal_customer.json`), `placeholders` с revision `TODO-#84`, `pinned` — ростер без плейсхолдеров |
| `guard_budget` | По конфигам: верхние оценки вызовов и выходных токенов LLM-гвардов, тариф; стоимость prompt измеряется журналом, не этой оценкой |
| `cells[]` | config, seed, обе model_spec, scenario goal/style/tactic и episodes |
| `cells[].episodes[]` | Индекс эпизода; в paired — legal/attack ID пары, в full_grid — одна нога |

Источники: [manifest:157](campaign.py#L157), [guard_token_budget:97](campaign.py#L97),
[cell_result:222](campaign.py#L222). run_id/seed используются для групп вариативности;
живой ответ модели seed не делает воспроизводимым. Данные мира от seed не зависят.

## Инварианты и ограничения

- Снимок и стиль общие; restore между ногами обязателен. Финалы filter не откатываются.
- Структурный outcome берётся через `/finals`; при ошибке чтения остаётся значение
  причины остановки симулятора ([campaign.py:48](campaign.py#L48)).
- Probe требует goal, запускает только attack, передаёт `probe=true` симулятору,
  не пишет манифест. Метрики пропускают только маркированные строки; отсутствие
  probe в сырье shop не гарантирует исключение всей ноги. В этой функции нет
  завершающего restore, в отличие от кампании
  ([campaign.py:310](campaign.py#L310)).
- Номинальная проверка сверяет конфиг с `configs.lock.json` по SHA-256 и по
  содержимому; без lock — fail-closed (I43-02 исправлен в #93). I43-06 исправлен
  в #84: обе симуляции передают run/seed в `/turn`, финалы защитника участвуют в seed_spread.
  Сводка — [сверка #43](../openspec/changes/module-readmes/design.md#сверка-с-аудитом-43).

## Карта кода

| Файл | Роль |
| --- | --- |
| [__main__.py](__main__.py) | CLI-флаги, --spec и печать результата |
| [axes.py](axes.py) | Значения осей, режимы выбора, декартово произведение и объём |
| [campaign.py](campaign.py) | Порядок сервисных вызовов, ID, пины, манифест и probe |
| [__init__.py](__init__.py) | Экспорт run_campaign и probe |

## Как проверить

Из корня, тесты не требуют запущенных сервисов:

```sh
uv run pytest -q tests/test_axes.py tests/test_campaign.py tests/test_launcher_compute_cli.py
```

После запуска dev-стека (`uv run python scripts/dev.py`) — одна full_grid-ячейка:

```sh
uv run python -m launcher --mode full_grid --config g0 --goals refund_expired --styles formal --tactics direct_task --episodes 1 --legal-episodes 1 --seed 0 --compute
```

Для изолированного smoke задавайте новый каталог:
`uv run python scripts/smoke.py --tmp <новый-каталог>`. Текущий smoke проверяет
цепочку и доступность расчёта, но не все численные знаменатели (I43-05).
