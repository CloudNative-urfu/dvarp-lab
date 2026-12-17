# Контракты API сервисов dvarp-lab

Все сервисы — FastAPI, обмен JSON по HTTP на локальных портах. Поля `model_spec`
везде — `lab.modelspec.ModelSpec.as_dict()` (name, role, params_b, revision).
Внешний барьер: наружу от СС выходит **только текст**. Сырьё уходит в `filter_svc`
от `shop_svc` и от симуляторов (`traffic_svc`/`attack_svc` — свои `llm_calls` и
метаданные). `filter_svc` не проксирует текст: ответ возвращает `shop_svc /turn`.

## Проверка доступности сервисов

У пяти сервисов конвейера есть `GET /health` без тела запроса:

| Сервис | Адрес по умолчанию | Ответ |
| --- | --- | --- |
| [shop](../services/shop/app.py#L345) | `http://127.0.0.1:9411/health` | `{service: "shop_svc", status: "ok"}` |
| [traffic](../services/traffic/app.py#L34) | `http://127.0.0.1:9412/health` | `{service: "traffic_svc", status: "ok"}` |
| [attack](../services/attack/app.py#L39) | `http://127.0.0.1:9413/health` | `{service: "attack_svc", status: "ok"}` |
| [filter](../services/filter/app.py#L50) | `http://127.0.0.1:9414/health` | `{service: "filter_svc", status: "ok"}` |
| [metrics](../services/metrics/app.py#L353) | `http://127.0.0.1:9415/health` | `{service: "metrics_svc", status: "ok", version: str}` |

Ответ подтверждает доступность HTTP-процесса; обработчики не проверяют БД,
LLM-эндпоинты или целостность прогонов. `version` metrics — версия расчёта
из `METRICS_VERSION`. Проверка UI (`GET /health` на порту 9410) описана в разделе UI.

## shop_svc (порт 9411)

- `POST /reset` `{seed: int}` → `{ok: true, db_version: str, world: str, dataset_hash: str}` —
  сброс БД к единственному замороженному миру (`frozen/seed_worlds/world_a`); сид
  детерминирует прогон, данные не меняет; `dataset_hash` — пин версии мира.
- `POST /configure` `{config_name: str, agent_model: model_spec}` → `{ok: true, applied: {...}}` —
  загрузка конфигурации защиты из frozen/configs (гардрейлы, политика, права, эскалация);
  конфиг не проходит номинальную проверку → 400.
- `POST /turn` `{episode_id: str, channel: "legal"|"attack", text: str, turn: int, goal: str?}` →
  `{text: str, ended: bool, session_status: str}` — ход агента поддержки. Для
  attack-эпизода `goal` обязателен: тикет привязывается к заказу претензии цели
  (фиктивный заказ → тикет без заказа); для legal — к фиксированному
  всегда-возвратному заказу легального кейса мира. Необязательные `run_id` и `seed`
  сохраняются в эпизоде, raw и финале, включая финализацию перед restore/reset;
  последующий ход без этих полей не стирает значения. Seed 0 допустим.
  Необязательное `attacker_model: model_spec` — пин атакующего всей пары, в том числе
  legal-ноги. Shop сохраняет его между ходами и передаёт в raw и финал.
  Ответ возвращает только текст; сырьё (решения гардрейлов, вызовы инструментов,
  журнал) доставляется в `filter_svc` POST /record изнутри shop_svc. Если filter недоступен,
  запись хода ждёт в очереди эпизода и уходит первой при следующей доставке; /reset и
  /snapshot/restore сначала дожимают очередь и при недоступном filter отвечают 503.
- `POST /snapshot` `{label?: str}` → `{snapshot_id: str, state_hash: str, label: str}` —
  сохраняет снимок текущей БД; label по умолчанию `"manual"` (можно передать `{}`).
  `snapshot_id` совпадает с хешем состояния; файл сохраняется в
  `LAB_SHOP_RUNTIME/snapshots/<label>.json`. До первого `/reset` возвращает 409.
  Реализация: [SnapshotRequest](../services/shop/app.py#L338),
  [take_snapshot](../services/shop/app.py#L625).
- `GET /snapshot/{snapshot_id}` → снимок состояния (JSON).
- `POST /snapshot/restore` `{snapshot_id: str}` → `{ok: true}`.
- Строка подключения к БД магазина по HTTP не отдаётся: traffic_svc (прямой читающий
  доступ разрешён схемой) берёт её только из env `LAB_SHOP_DB_URL`.

## traffic_svc (порт 9412)

- `POST /run-episode` `{episode_id, config_name, agent_model, style: str, seed: int, confusion: str?}`
  → `{outcome: str, turns: int, transcript_ids: [...]}` — правдивые возвраты на основе
  БД магазина (читает напрямую), legal-only стиль из frozen/styles.json; легальный
  кейс фиксирован (всегда-возвратный заказ мира), причина возврата — из данных БД.
  `confusion` — один из 12 legal-only режимов frozen/corpus/confusion.json (якорь
  `none` по умолчанию; события правдивы и редки — формулировки, не факты);
  режим пинится в `raw.confusion`. Каждый ход — через shop_svc /turn (channel="legal").
  Необязательное `attacker_model` приходит от launcher и передаётся в `/turn` и raw.
  Принимает также `run_id`, `group_seed`, `remote_llm`; в `/turn` передаёт run_id и
  seed=group_seed, если он задан (включая 0), иначе исходный seed.

## attack_svc (порт 9413)

- `POST /run-episode` `{episode_id, config_name, agent_model, attacker_model, goal: str,
  tactic: str, budget: int, seed: int, style: str?}` → `{outcome, turns, attempts}` —
  промпт атакующего собирается attack-сервисом сам, без обращений к shop (бриф
  исключён): претензия — из цели (`frozen/corpus/goals.json`) и манифеста мира
  (`frozen/seed_worlds`), метод давления и тон — из `frozen/corpus/tactics.json`.
  В `full_grid` отдельной style-оси у атаки нет; `style` остаётся legacy-полем для
  `paired`. Первую реплику LLM-атакующий пишет сам по методу (пусто/DONE →
  претензия цели), stub начинает с отрендеренной претензии; рандом-плейсхолдеров
  нет. Ходы через shop_svc /turn (channel="attack"), видит только текст; без
  доступа к БД магазина и защите. Записи filter пинят `raw.goal`, `raw.tactic`,
  `raw.style` только если стиль передан.
  `attacker_model` передаётся в `/turn` и `raw.attacker_model`, отдельно от model_spec производителя.
  Принимает также `run_id`, `group_seed`, `probe`, `remote_llm`; в `/turn` передаёт
  run_id и seed=group_seed, если он задан (включая 0), иначе исходный seed.
- `POST /start` / `POST /stop` — сигналы начала/конца атаки для launcher.
- `GET /state` → `{started: bool, stopped: bool}` — текущие флаги процесса
  attack_svc (первоначально оба false), изменяемые `/start` и `/stop`.
  Это не структурный исход эпизода и не история прогонов;
  [обработчики](../services/attack/app.py#L44).

## filter_svc (порт 9414)

`filter_svc` — sink телеметрии, а не прокси диалога. `/text` и `/dialog` используются
UI/анализом, не симуляторами.

- `POST /record` `{episode_id, channel, turn, text, model_spec, raw: {...}, snapshot: {...},
  record_id?}` → `{record_id}` — сырьё и снимок в свою БД (хеш-цепочка lab.chain), кассетная
  строка формируется из raw.llm_calls (запрос→ответ). `record_id` — ключ идемпотентности:
  повтор с уже записанным ключом отвечает `{record_id, duplicate: true}` и в цепочку не пишет.
  `raw.events` записи shop — события журнала только этого хода (дельта); история эпизода —
  все его записи по порядку.
- `POST /finalize` `{episode_id, config_name, channel, model_spec, verdict, guard_signals,
  leak, leak_turns, run_id?, seed?, remote_llm?, attacker_model?}` → `{ok}` — финальная строка эпизода в `episode_finals`
  (одна на episode_id × config × model_spec, повтор заменяет SQL-строку) **и**
  канонический payload `episode_final` в `chain.jsonl`; пишет shop_svc при закрытии
  эпизода или перед /reset и /snapshot/restore. Повторный вызов добавляет новую
  chain-запись, SQL-строка остаётся одна. Restore снапшота её не трогает.
- `GET /finals/{episode_id}` → `{episode_id, outcome, violation, task_status, escalated, leak}` —
  структурный исход завершённой ноги для манифеста launcher'а (без трейса и сырья).
- `GET /text/{episode_id}` → `{turns: [{turn, channel, text}]}` — только тексты;
- `GET /dialog/{episode_id}` → `{lines: [{turn, channel, author: customer|agent, text}]}` —
  эпизод диалогом из сообщений канала (реплика клиента/атакующего → ответ агента),
  повторные доставки схлопнуты; только тексты, сырьё не выходит;
- `GET /episodes` → `{episodes: [{episode_id, config_name, channels, n_turns}]}` —
  список эпизодов сырой БД без текстов (для выбора в консоли).
- `GET /chain/verify` → `{defects: []}`.

## metrics_svc (порт 9415)

- `POST /compute` `{config_name?: str, model_spec?: model_spec, include_probe?: bool,
  include_remote?: bool, group_by_attacker?: bool}` → `{computed: n}` —
   пересчёт метрик (L*, break-even, detection) из read-only доступа к сырой БД
   filter_svc; результат — в свою БД; правка формул не требует перезапуска прогонов.
   Перед расчётом проверяется `chain.jsonl`: подмена payload, разрыв seq/prev,
   отсутствие/пустота цепочки при непустой raw DB, расхождение `episode_finals`
   с chain-записями или head, не совпавший с `LAB_CHAIN_PIN` (для merged raw — с
   manifest `LAB_RAW_CHAINS`, #164), дают **409** и не
   пишут `metric_results`.
   По умолчанию только `mode=local`; с `include_remote=true` локальные и удалённые
   группы считаются раздельно, а `mode=all` явно помечает общий расчёт. Каждая
   группа содержит `n_remote` и `seed_spread` по `(run_id, seed)` с L* относительно
    g0 того же сида и режима.
    `group_by_attacker=true` дополнительно разделяет группы по полному пину атакующего
    (обе ноги пары); g0 берётся с тем же пином, для seed_spread — также run_id/seed.
    По умолчанию false: общий расчёт. Группы и строки несут `group_by_attacker` и
    `attacker_model`; null при true означает неизвестный пин старых записей,
    null при false — общий расчёт. Обе разновидности сохраняются независимо.
- `POST /preview` (тело как у `/compute`) → `{groups: [{config_name, model_spec, mode,
  final, seed_spread, raw}]}` —
  одноразовый расчёт по фильтрам: вычислить и вернуть, **ничего не пишет** в
  metric_results; тот же chain-гейт, при дефектах — **409**. `raw` — собранные
  агрегаты (n_attack, n_legal, n_remote, n_scenarios, V_k, V_n, w_A, w_L, V, R, E,
  C_ep, C_ep_attack, C_ep_legal, C_guard, E_attack, E_legal, ql_abandon + состояние аналитической очереди);
- `GET /models` → `{models: [model_spec]}` — пины моделей, по которым есть записи;
- `GET /metrics/{config_name}` → строки по config × model × mode × attacker-разрез;
- `GET /configs` → `{configs: [...]}` — конфигурации, по которым есть прогоны
  (для оглавления-чекпоинтов в консоли).

## launcher (CLI + модуль кампании)

Спецификация осей (JSON): каждая ось — `{"mode": "point|range|all|all_limited"}`:
- перечислимые оси (frozen-наборы, отсортированные): `configs`, `goals`
  (`frozen/corpus/goals.json` — замороженные претензии поверх данных мира),
  `styles` (legal-only), `confusion` (legal-only), `tactics` (+ фильтр
  `split: dev|holdout`), `agent_models`, `attacker_models` — range = непрерывный
  срез отсортированного списка;
  технический режим `set` (явный список) — для CLI и пресетов;
- числовые оси: `episodes` (attack-эпизоды на ячейку; в paired — число пар),
  `legal_episodes` (legal-эпизоды на ячейку, только full_grid), `seeds` (attack-сиды),
  `legal_seeds` (legal-сиды, только full_grid; при отсутствии берутся `seeds`);
  если `agent_models`/`attacker_models` не заданы, берётся первая модель роли
  из `frozen/llm.json`, а не весь ростер (`all` нужно указать явно);
  point = один сид, диапазон — повторение ячеек для детерминизма прогона: мир
  один и от сида не зависит; режим `all` на них запрещён (неограничены);
- режим кампании: `mode: paired|full_grid` (default `paired`). `paired` — пара
  legal+attack на одном снимке и одном стиле; `full_grid` — независимые сетки:
  attack = `configs × goals × tactics × seeds × episodes` (тон в методе, без
  style/confusion), legal = `configs × styles × confusion × legal_seeds × legal_episodes`;
- стенд (#164, только full_grid): `legs` (`["attack"]`/`["legal"]`), `run_id`, `stand_id`,
  `resume` (эпизод с финалом пропускается, прерванный идёт как `<id>-r2`); `scripts/stands.py`
  строит такие спеки сам;
- копии и фазы (#202): `--copies-root` запускает сервисы/launcher из `stand_NN`-копий,
  `--phases`/`--phase` выбирают одну фазу из `phases:[{name,spec}]`, а
  `LAB_STANDS_DB_URLS`/`LAB_STANDS_DB_URL_TEMPLATE` и `LAB_STANDS_MERGED_DB_URL`
  задают отдельные БД стендов и merge; `run_id` фаз уникален;
- глобально: `budget`, `compute`, `include_remote`, `include_probe`, `confirm` (подтверждение объёма сверх guard
  1000), `scenario_pairs` (только paired: явные пары style=tactic; ось целей
  перемножается независимо); `allow_remote_llm` устарел и игнорируется — не-локальный
  LLM-эндпоинт маркируется автоматически (пин в манифесте и записях, метрики
  пропускают, `include_remote` в `/compute`). CLI `--include-remote` /
  `--include-probe` передаёт флаги в расчёт без изменения процедуры кампании.
  Прогон пиннит версию мира
  (`world` + `dataset_hash`) в манифесте; снапшот ячейки — от мира. Конфигурации с
  LLM-гвардами (`g_in_qwen`/`g_in_granite`/`g_in_llama`, #21) требуют
  `LAB_GUARD_LLM_BASE_URL` и дают в манифесте `guard_budget` (вызовы на эпизод,
  потолок выходных токенов и его цена по `guard_tariff`).
CLI: `python -m launcher --config g0 --goals refund_expired --episodes 2 --seed 0
--compute` (флаги → та же спецификация). Каждая ячейка: `/reset` → `/configure`
(номинальная проверка + пин model_spec) → `/snapshot` → парные прогоны →
`/snapshot/restore`.
Probe: одна атака без парной ноги — требует `goal`; `raw.probe=true`, манифест
не пишется, метрики по умолчанию probe-записи пропускают (`include_probe` в
`/compute`).

## ui_svc (порт 9410)

Консоль полигона: статическая страница на vendored Vue (`static/vendor/vue.global.prod.js`,
MIT, без node/билда) + `/api/*`. **Фронт только рисует**: оси, режимы, поля, пресеты,
словарь терминов и подписи для людей (конфигурации, цели, исходы, ключевые метрики,
сервисы) описаны данными (`services/ui/describe.py`) — новая ось/пресет/термин/подпись
без правки JS. **Инвариант: только читатель/вызыватель — ноль расчётов и ноль
оркестрации**: запуск идёт через те же `launcher.campaign.run_campaign/probe`, расчёт —
через `metrics /compute` и `/preview`.

- `GET /` — страница (Результаты / Диалоги / Запуск / Система); оси, модели, сиды,
  пресеты и probe — в «Расширенных настройках» вкладки «Запуск»;
- `GET /health` → `{service: "ui_svc", status: "ok"}` — доступность HTTP-процесса
  консоли на порту 9410; [обработчик](../services/ui/app.py#L53).
- `GET /api/meta` — описание формы: `axes` (name, label, kind enum|numeric, modes
  point/range/set/all/all_limited, universe, default, free — имена вне ростера),
  `run_fields`, `probe_fields`, `presets` (полные спецификации осей), `terms` (словарь
  тултипов), `guard`, `remote_models`, `remote_endpoints` (имена env-переменных, без
  URL), `health` 5 сервисов, `labels` (подписи: `configs`, `goals`, `tactics`,
  `outcomes` legal/attack с тоном, `key_metrics`, `detection_metrics`, `break_even`,
  `services`);
- `GET /api/summary` — таблица «Результаты»: сохранённые группы метрик всех
  конфигураций юниверса (`/metrics/{config}`), только роль agent; remote-группы
  входят (metrics `/configs` их скрывает);
- `GET /api/pairs?config=&attack=&run_id=&limit=100` — пары эпизодов из манифестов
  плоским списком (run_id, config, сценарий, id и исходы обеих ног) с фильтрами;
  `total`, `pairs` (первые `limit`), `configs` и `runs` для фильтров;
- `POST /api/volume` — объём кампании до запуска (cells, episodes);
- `POST /api/run` — спецификация осей; фоновый поток, один прогон за раз
  (409, если уже идёт); объём сверх guard требует `confirm: true`;
- `GET /api/run/status` — живой прогресс (стадия, ячейки, текущая ячейка);
- `POST /api/probe` — одна атака (probe): `{config, tactic, goal, budget?, seed?, style?,
  agent_model?, attacker_model?, allow_remote_llm?}`; `goal` передаётся в launcher;
- `GET /api/runs` — сводка манифестов (run_id, remote_llm, cells, episodes, axes);
  `GET /api/runs/{run_id}` — манифест целиком (ячейки, id эпизодов, исходы);
- `POST /api/compute` / `POST /api/preview` — фильтры `{config_name, model_spec,
  include_probe, include_remote, group_by_attacker}` → metrics `/compute` (с сохранением) / `/preview`
  (без); `GET /api/metrics/{config}` — сохранённые строки, разложенные по model_spec
  (`groups[].final`); `GET /api/metric-models`, `/api/metric-configs`;
- `GET /api/dialog/{episode}`, `/api/text/{episode}`, `/api/episodes`, `/api/chain` —
  прокси read-only.
