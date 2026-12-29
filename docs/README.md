# Документация dvarp-lab

Корень `docs/` — человеко-читаемые документы. `docs/kb/` — agent-first материалы:
структура и формулировки там оптимизированы под машинное чтение, но человеку они
тоже полезны. `docs/diagrams/` — схемы.

## Для человека

| Документ | О чём |
| --- | --- |
| [architecture.md](architecture.md) | Компоненты, потоки данных, схемы v3. |
| [defense-questions.md](defense-questions.md) | 28 вопросов комиссии и краткие ответы со ссылками на источники (#232). |
| [api.md](api.md) | Контракты эндпоинтов и формат осей кампании. |
| [validity.md](validity.md) | Граница претензий, угрозы валидности, переносимость. |
| [pre-registration.md](pre-registration.md) | Пререгистрация кампании v6. |
| [pre-registration-plan.md](pre-registration-plan.md) | Практический план кампании v6. |
| [stand-acceptance.md](stand-acceptance.md) | Приёмка PostgreSQL-стендов. |
| [postgres-backup.md](postgres-backup.md) | Dump, restore и архивирование схем. |
| [live-micro-readiness.md](live-micro-readiness.md) | Датированная live-микро-приёмка. |
| [economics-assumptions.md](economics-assumptions.md) | Происхождение экономических констант и модели очереди. |
| [PROVENANCE.md](PROVENANCE.md) | Происхождение подсистем и карта вклада. |

## Для агента

| Документ | О чём |
| --- | --- |
| [kb/README.md](kb/README.md) | Индекс agent-first документов. |
| [kb/agent-manual.md](kb/agent-manual.md) | Критичные инварианты и правила работы. |
| [kb/canon-drift-audit.md](kb/canon-drift-audit.md) | Аудит расхождений с каноном. |
| [kb/lab-gap-review.md](kb/lab-gap-review.md) | Разбор lab-gap записей аудита. |

## Схемы

| Путь | Что |
| --- | --- |
| [diagrams/v3/](diagrams/v3/) | Актуальные схемы v3: общая, сервисы, метрики, легенда. |
| [diagrams/legacy/scheme.svg](diagrams/legacy/scheme.svg) | Старая схема, оставлена как история. |
