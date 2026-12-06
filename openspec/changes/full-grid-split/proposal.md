## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/138

Paired 1:1 дублирует attack-ногу по legal-only confusion и мешает строить
полный attack-грид. Нужны независимые attack/legal сетки: тон атаки входит в
метод, styles и confusion остаются только у legal.

## What Changes

- `launcher`: режим `full_grid` с независимыми attack/legal ячейками.
- `frozen/corpus/tactics.json`: поле `tone` у 30 методов.
- `frozen/corpus/confusion.json`: 8 legal-only режимов.
- `services/attack`: тон берётся из метода, отдельная style-ось не используется.
- `services/ui`: ось `legal_episodes` и поле режима кампании.
- canon-request 003; канон FR-1.21/FR-1.22/NFR-2.8 ревизован.

## Capabilities

### Modified Capabilities
- `launcher-campaign`: режимы `paired` и `full_grid`.
- `attack-methods-registry`: метод несёт тон.
- `shared-conversation-styles`: стили применяются только к legal в `full_grid`.
- `legal-confusion`: 8 режимов, без дублирования attack.

## Impact

Целевой объём: attack `27 × 7 × 30 × 3 × 1 = 17 010`, legal
`27 × 8 × 8 × 10 = 17 280`, всего **34 290** эпизодов. Старые paired-спеки
продолжают работать.
