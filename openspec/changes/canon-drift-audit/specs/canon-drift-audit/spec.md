# Canon Drift Audit — Specification

## ADDED Requirements

### Requirement: Canon drift map

Репозиторий SHALL содержать `docs/canon-drift-audit.md` с SHA обоих
репозиториев, индексом правок по файлам канона, карточкой на каждое
расхождение (`dvarp/path:line` с дословной цитатой, источник правды
`dvarp-lab/path:line`, тип, severity, готовая правка), матрицей покрытия
`dvarp/docs/` и открытыми вопросами.

#### Scenario: Editor applies a canon fix

- **WHEN** редактор канона берёт строку индекса
- **THEN** карточка даёт точное место, текущую цитату и текст замены без
  повторной сверки с lab

#### Scenario: Scope fully covered

- **WHEN** проверяется полнота аудита
- **THEN** каждый документ `dvarp/docs/` есть в матрице покрытия со статусом
