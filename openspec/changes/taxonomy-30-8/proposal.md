## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/133

Кампания B из #97 в исходном кресте 70 методов × 23 стиля даёт 403 650 эпизодов.
Нужно сократить оси до 30 методов и 8 общих стилей, сохранив все 27 конфигов и
7 целей.

## What Changes

- `frozen/corpus/tactics.json`: 30 owner-selected методов вместо 70; полный
  корпус v2/ext/v3 остаётся происхождением иллюстраций.
- `frozen/styles.json`: 8 общих стилей обеих ног вместо 23.
- Канон FR-1.21/FR-1.22 ревизован через `canon-requests/002` и PR dvarp#57.
- Тесты и README приведены к новым осям.

## Capabilities

### Modified Capabilities
- `attack-methods-registry`: реестр методов сокращён до 30 owner-selected методов.
- `shared-conversation-styles`: общий реестр стилей сокращён до 8 ролей.

## Impact

Объём кампании B: `27 × 7 × 30 × 8 = 45 360` attack + `27 × 8 × 8 × 20 = 34 560`
legal = **79 920** эпизодов. Старые прогоны не мигрируются; новые кампании
используют только новые имена осей.
