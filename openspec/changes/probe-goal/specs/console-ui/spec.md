## ADDED Requirements

### Requirement: Probe goal forwarded from the console
`POST /api/probe` SHALL принимать `goal` (цель из `frozen/corpus/goals.json`) и
передавать её в `launcher.probe` без изменений; проверка наличия цели остаётся
в launcher.

#### Scenario: Probe with a goal
- **WHEN** `POST /api/probe` вызван с `goal=refund_expired`
- **THEN** ответ 200, а attack `/run-episode` получает `goal=refund_expired`

#### Scenario: Probe without a goal
- **WHEN** `POST /api/probe` вызван без `goal`
- **THEN** ответ 400 с текстом launcher «probe требует цель»
