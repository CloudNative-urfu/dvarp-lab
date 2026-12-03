## ADDED Requirements

### Requirement: Configuration lock documentation matches runtime
Документация магазина, launcher и frozen SHALL описывать текущую проверку
конфигурации по `configs.lock.json`: SHA-256 файла, сравнение переданного
объекта с frozen-файлом и fail-closed при отсутствии lock.

#### Scenario: Reader checks lock behavior
- **WHEN** читатель открывает `services/shop/README.md`, `launcher/README.md`
  или `frozen/README.md`
- **THEN** он видит fail-closed сверку с lock, а не утверждение, что SHA-256
  не проверяется

### Requirement: Smoke documentation matches service count
Описание smoke SHALL указывать 6 сервисов: 5 конвейера и UI.

#### Scenario: Reader runs smoke
- **WHEN** читатель открывает docstring `scripts/smoke.py` или
  `docs/agent-manual.md`
- **THEN** число сервисов совпадает с фактическим списком `SERVICES`

### Requirement: Attack opening documentation matches stub and live behavior
Docstring `services/attack/episode.py` SHALL различать stub и live-LLM:
stub начинает с отрендеренной претензии, live-LLM генерирует opening с
fallback на претензию.

#### Scenario: Reader inspects attack episode
- **WHEN** читатель открывает `services/attack/episode.py`
- **THEN** описание opening соответствует `StubAttacker` и `LlmAttacker`
