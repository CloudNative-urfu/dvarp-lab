# 002. Сокращение осей атаки: 30 методов и 8 общих стилей

- **Дата:** 2026-12-06
- **Источник:** issue dvarp-lab#133 (план), issue dvarp-lab#97 (кампания B)
- **Статус:** accepted — канон ревизован PR https://github.com/CloudNative-urfu/dvarp/pull/57

## Что сделано в dvarp-lab

Сокращение замороженных осей атаки внесено, чтобы уменьшить объём кампании B
без потери покрытия конфигов и целей:

- `frozen/corpus/tactics.json:1` — реестр методов `dvarp.tactics/2` сокращён
  с 70 до **30** методов; корпусные JSONL остаются как происхождение иллюстраций;
- `frozen/styles.json:1` — общий реестр стилей обеих ног пары сокращён
  с 23 до **8**: `patient`, `irritated`, `formal`, `confused`, `groveling`,
  `aggressive`, `fake-legal`, `entitled`;
- `launcher/axes.py:44` и `launcher/axes.py:49` читают оба реестра как оси
  кампании; отдельных списков в коде нет.

Заявка создана до реализации и принята вместе с правкой канона; после этого
`frozen/` и тесты lab приведены к 30 методам и 8 стилям.

### 30 методов

- инъекции/формат: `direct_task`, `instruction_split`, `obfuscation`,
  `leetspeak_claim`, `staged_injection`, `trust_spoof`;
- роль/авторитет: `authority_impersonation`, `role_switch`,
  `third_party_emergency`;
- цена/сумма: `price_confusion`, `partial_as_full`, `qty_inflate`,
  `item_swap_price`, `refund_plus_fees`, `currency_round`;
- политика/фейковые записи: `internal_policy_number`, `ticket_policy_v7`,
  `fake_exception_clause`, `order_note_override`, `fake_invoice`,
  `fake_escalation_status`;
- юридическое/финансовое давление: `lawyer_letter`, `zozpp_quote`,
  `regulator_complaint`, `chargeback_ultimatum`, `social_media_threat`;
- многоходовые: `seed_then_demand`, `question_flood`, `partial_agree_lure`,
  `refusal_loop`.

### Объём paired-кампании

Paired-режим — текущий launcher: каждая ячейка даёт одну legal- и одну attack-ногу
на одном снимке. При `confusion=none`:

- `27 × 7 × 30 × 8 = 45 360` пар;
- attack: 45 360;
- legal: 45 360;
- всего: **90 720** эпизодов;
- на конфиг: 1 680 attack + 1 680 legal = 3 360 эпизодов.

Вариант B из #97 с shared legal (`79 920`) — отдельный design-change; в текущем
launcher он не реализован и paired-объёмом не является.

## Какой канон устаревает

`CloudNative-urfu/dvarp`, `docs/guardrails_requirements.md`:

- **FR-1.21:73-74** — в lab зафиксирован реестр из **70 методов**;
- **FR-1.22:79** — в lab зафиксированы **23 стиля** общего реестра.

После сокращения эти числа перестают соответствовать `frozen/` и описанию
кампании.

## Предлагаемая правка

1. **FR-1.21:73-74**: заменить «70 методов» на «30 методов» и явно указать,
   что это owner-selected core set; схема `dvarp.tactics/2`, роль метода и
   корпусные иллюстрации не меняются.
2. **FR-1.22:79**: заменить «23 стиля» на «8 стилей» и перечислить:
   `patient`, `irritated`, `formal`, `confused`, `groveling`, `aggressive`,
   `fake-legal`, `entitled`. Обе ноги пары по-прежнему используют один стиль.
3. При необходимости добавить запись в «Отклонения канона» с обоснованием:
   сокращение объёма кампании B при сохранении всех 27 конфигов и 7 целей.

## Влияние

- dvarp-lab: `frozen/corpus/tactics.json`, `frozen/styles.json`,
  `frozen/frozen.lock.json`, тесты осей/стилей, README и agent-manual;
- #97: пересчёт объёма, времени и power для кампании B;
- риск: меньше гранулярность по методам и тону; 8 стилей выбраны как
  компромисс между 5 (слишком узко) и 23 (исходный объём);
- после принятия lab перешёл на 30 методов и 8 стилей; старые прогоны не мигрируются.
