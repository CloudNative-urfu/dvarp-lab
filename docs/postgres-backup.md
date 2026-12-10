# Резервная копия run data (#152)

[`scripts/backup_run.py`](../scripts/backup_run.py) работает после завершённого
merge: `partial=false`, рассчитанные метрики, raw и metrics в одной PostgreSQL БД.
Сервисы кампании перед копированием остановлены. Нужны `pg_dump`/`pg_restore`,
права чтения таблиц и переименования stand-схем. Восстановление — в отдельную
заранее созданную пустую БД, совместимой версией PostgreSQL CLI.

```sh
LAB_STANDS_RAW_DB_URL='postgresql+psycopg://localhost/dvarp_raw' \
LAB_RESTORE_DB_URL='postgresql+psycopg://localhost/dvarp_restore' \
  uv run python scripts/backup_run.py --dir runs/campaign --out backups/campaign
```

Пароль, если он необходим, задаётся окружением. Скрипт передаёт URL-пароль
утилитам через PGPASSWORD, без пароля в argv и в отчёте. SQLite-магазин в этот
backup не входит. Параметр `password` в query URL отклоняется до запуска утилит.
Исследовательские свидетельства — raw, metrics, manifests,
цепочки и кассеты. При раздельных PostgreSQL БД raw/metrics скрипт отказывает.

## Процедура

1. Проверяет завершённый merge, схемы из plan, счётчики public и пустоту БД
   восстановления, наличие каждого per-run manifest из `plan.units`.
   Новый backup-каталог должен быть вне каталога кампании.
2. Удерживает SHARE locks на run-data таблицах до конца проверки/архивирования:
   запись SQL блокируется. Занятые писателем таблицы дают немедленный отказ.
3. Копирует plan, merged manifest, per-stand run manifests, chain и кассеты.
   Проверяет хеши файлов и головы цепочек; пути chain в копии manifest указывают
   на скопированные файлы, оригинальные файлы не изменяются.
4. Делает `pg_dump -Fc`, восстанавливает его через `pg_restore --exit-on-error`.
   Сверяет число строк и SHA-256 канонического содержимого каждой run-data
   таблицы public/stand, включая model_spec, remote_llm и метрики.
5. Только после успешной сверки переименовывает схемы в
   `archive_<id>_stand_NN` одной SQL-транзакцией. `public` остаётся merged raw/metrics.
   После успешного commit `backup.json` получает `verified=true` и карту архивных
   имён; до этого `verified=false`, включая отказ переименования или commit.

Ошибка dump/restore или несовпадение данных оставляет stand-схемы исходными.
Частичные backup-каталог и БД восстановления сохраняются для диагностики;
для новой попытки нужны новые пустые назначения. Повторно существующий backup
не перезаписывается. `verified=true` означает завершение проверки копии и
архивирования схем; `archived_schemas` содержит итоговую карту переименования.
Если запись итогового отчёта после commit не удалась, проверьте имена схем в БД:
отсутствие `verified=true` само по себе не доказывает, что переименование не состоялось.

## Восстановленные цепочки и пересчёт

В `LAB_RAW_DB_URL`/`LAB_METRICS_DB_URL` укажите восстановленную БД; в
`LAB_RAW_CHAINS` — `backups/campaign/campaign/merged/manifest.json`.
Запустите обычный metrics compute. При переносе backup на другую машину сначала
скорректируйте абсолютные `chains[].path` в копии manifest; сами цепочки не меняйте.

Приёмка: dump реального двухстендового PostgreSQL-прогона восстановлен в чистую БД;
все строки совпали, chain defects=[], повторный compute записал 112 метрик.
В исходнике public сохранил 4 turns и 2 финала, stand_00/01 архивированы.
Свидетельства: `/tmp/opencode/dvarp-152-backup-2/backup.json`,
`/tmp/opencode/dvarp-152-restore-2-check.json`.

Тесты с отдельными временными БД (роль должна иметь CREATEDB):

```sh
LAB_TEST_POSTGRES_URL='postgresql+psycopg://localhost/dvarp_test' \
  uv run pytest -q tests/test_backup_run.py
```

Кроме успешного цикла проверяются отказ restore, подмена восстановленной строки
и сбой второго переименования: исходные имена схем сохраняются (первое
переименование откатывается), `verified` остаётся false.
