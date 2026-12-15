# Design — ui-run-fixes

## Episode ID

`attack_signature` остаётся сценарной сигнатурой (без config) и не меняет seed.
`_episode_scope` добавляет config в читаемый префикс id обеих ног. Это различает
`g0` и `g_layered` в raw/finals/`/dialog` и не требует config-aware эндпоинтов.
`_bounded_episode_id` сохраняет лимит 128.

## Outbox

У каждого `Episode` — `RLock`. `_finalize`, `_flush` и добавление записи в `/turn`
сериализуются; параллельные `/reset`/`/snapshot/restore` больше не делят список и не
падают на `pop(0)`. `record_id` остаётся идемпотентным ключом.

## CRLF и lock

`configs.lock.json` хранит SHA-256 LF-байтов. `configlock` нормализует CRLF→LF перед
хешированием; `.gitattributes` фиксирует `eol=lf` для текста и SVG. `frozen/frozen.lock`
уже использует нормализованный `repro.sha256_file`.

## Remote customer

`check_customer_model` для не-локального `LAB_CUSTOMER_LLM_BASE_URL` не гейтит имя:
это remote-верификация, размер пишется как `remote-verification`/None. Локальный
контур по-прежнему требует точное frozen-имя и размер.

## Thinking off

`services/traffic/record.py` принимает `extra_body`; live customer/attacker передают
`{"reasoning": {"enabled": False}}`. Shop-агент и гарды уже используют
`LIVE_EXTRA_BODY`. Remote-провайдер может игнорировать поле, но запрос детерминирован.

## UI

`/api/run` получает `include_remote` из галочки «учитывать облачные прогоны»; run
compute сразу заполняет remote-результаты. `/api/volume` возвращает `mode`, `pairs`,
`dialogues`; фронт пишет «N пар (2N диалогов)». Progress передаёт
`units_done`/`units_total`; `RunStatus` показывает шаг, не «ячейку N из 2».

## Smoke/dev

`smoke.py` всегда использует системный `tempfile.mkdtemp`, без `/tmp/opencode`.
`dev.py` больше не обещает несуществующий `--port-base`.

## README

Добавлены prereqs, NixOS/Python, `LAB_RUNS_DIR` для CLI+UI, smoke после остановки dev,
`--fresh`/`--tmp`.
