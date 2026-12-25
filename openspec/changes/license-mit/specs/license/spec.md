## ADDED Requirements

### Requirement: Repository SHALL be distributed under the MIT License
Репозиторий SHALL содержать `LICENSE` с текстом MIT и строкой
`Copyright (c) 2026 dvarp-lab contributors`; `pyproject.toml` SHALL указывать
`license = "MIT"`; README SHALL содержать раздел «Лицензия» со ссылкой на
`LICENSE` и `CONTRIBUTORS.md`.

#### Scenario: License file present
- **WHEN** читатель открывает корень репозитория
- **THEN** `LICENSE` содержит текст MIT и строку копирайта

### Requirement: Contributor consents SHALL be recorded
`CONTRIBUTORS.md` SHALL перечислять контрибьюторов с датой согласия и ссылками
на комментарий-согласие в issue #233 и на Approve в PR; PR с `LICENSE` SHALL NOT
быть смержен до получения четырёх согласий.

#### Scenario: Consent recorded
- **WHEN** участник оставляет комментарий-согласие в #233 и одобряет PR
- **THEN** его строка в `CONTRIBUTORS.md` содержит имя, дату и обе ссылки
