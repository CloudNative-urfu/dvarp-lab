## MODIFIED Requirements

### Requirement: Campaign compute selection
Launcher SHALL передавать CLI-флаги `include_remote`/`include_probe` в
`POST /compute`, не меняя процедуру сбора. Сырой seed SHALL содержать исходный
сид группы, тогда как сэмплинг ног использует производный сид.

#### Scenario: Explicit remote compute
- **WHEN** CLI запускает кампанию с `--compute --include-remote`
- **THEN** launcher передаёт `include_remote=true` в metrics_svc

#### Scenario: Pair grouping
- **WHEN** legal и attack ноги одной ячейки используют разные производные сиды
- **THEN** сырые записи обеих ног содержат одинаковый исходный seed группы

#### Scenario: Defender receives campaign metadata
- **WHEN** traffic или attack отправляет ход shop
- **THEN** /turn получает run_id и group_seed при наличии, иначе seed, включая ноль
- **AND** shop сохраняет эти поля в raw и финале, в том числе перед restore/reset

#### Scenario: Later turn omits metadata
- **WHEN** следующий ход эпизода не содержит run_id и seed
- **THEN** shop сохраняет ранее известные значения в raw и финале
