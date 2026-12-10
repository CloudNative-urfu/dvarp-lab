## Решение

`postgresql+psycopg://` соответствует синхронному SQLAlchemy-коду сервисов.
В каждом процессе и для каждого URL сохраняется один engine под блокировкой:
одновременные первые обращения не создают независимые пулы.

Каждый PostgreSQL engine: `pool_size=1`, `max_overflow=0`, `pool_pre_ping=True`.
Три engine на стенд дают потолок 3 соединения; 32 стенда — 96, 64 — 192.
Число предполагает один worker каждого сервиса и стабильные URL до перезапуска.
Preflight runner должен учитывать резерв администратора, merged reader/writer,
dump/restore и сторонних подключений сверх этого бюджета.

Raw-read-only hook сохраняется. `_finals` инспектирует `session.connection()`:
инспекция engine после SELECT иначе пытается занять второй слот и блокируется.
SQLite сохраняет прежний режим открытия, включая read-only metrics.

Схема заранее создаётся оператором/runner и задаётся через URL
`?options=-csearch_path%3Dstand_00` для raw и metrics. Общий `public` не добавляется
в search_path стенда. Изоляция схем разделяет данные, но не права одного DB-user.

## Проверки

На реальном PostgreSQL: второй checkout получает timeout; освобождённый слот
повторно использует backend PID. Полный HTTP/ASGI-путь record/finalize/compute
с коротким timeout выявляет вложенные checkout, проверяет таблицы в схеме,
идемпотентность record_id, model_spec, local/remote и chain/кассеты.
