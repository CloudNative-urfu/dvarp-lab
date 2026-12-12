# Заявки на изменение канона

Канон исследования живёт в репозитории `CloudNative-urfu/dvarp`
(`docs/guardrails_requirements.md`, требования FR-1.x/NFR-2.x). Из задач
dvarp-lab он **напрямую не редактируется** — вместо этого здесь создаётся
заявка на изменение.

## Структура

```
canon-requests/
├── README.md    # правила, шаблон, реестр
├── pending/     # заявки в работе: статус open (или rejected с причиной)
└── accepted/    # заявки, влитые в канон: есть PR в `dvarp`, статус accepted + ссылка
```

Заявка лежит в `accepted/` только когда правка канона реально смержена в
`dvarp` (файл не удаляется — остаётся как запись о принятом изменении).

## Правила

- Заявка создаётся **в том же коммите**, что и изменение dvarp-lab, которое
  её вызвало (в `pending/`), и упоминается в его issue/openspec-change.
- Имя файла: `NNN-<slug>.md` (сквозная нумерация dvarp-lab с `001`; счётчик
  независим от прототипских заявок), slug — латиницей в kebab-case.
- Язык — русский; `path:line` обязательны (ссылки на код dvarp-lab и на
  документы канона).
- Заявка не редактирует канон и не дублирует его текст целиком — только
  указывает, что устаревает и что предлагается.
- О расхождении агент сообщает владельцу (комментарий в issue/чат) сразу
  при создании заявки; правка канона — решение владельца.
- Принятие заявки — отдельным PR в `dvarp`; после мержа файл переносится в
  `accepted/`, статус обновляется ссылкой на PR.
- Если заявка отклонена — статус `rejected` с причиной; файл остаётся в
  `pending/`.

## Шаблон

```markdown
# NNN. <Краткое название изменения канона>

- **Дата:** YYYY-MM-DD
- **Источник:** issue/openspec-change dvarp-lab (ссылки)
- **Статус:** open | accepted | rejected (+ ссылка на PR в `dvarp`)

## Что сделано в dvarp-lab

Кратко: что изменено и почему это затрагивает канон; ссылки `path:line`.

## Какой канон устаревает

Документ `dvarp` (путь), раздел, FR/NFR; что именно перестаёт
соответствовать.

## Предлагаемая правка

Формулировка (раздел/пункт), которую предлагается внести в канон; при
необходимости — запись в «Отклонения канона».

## Влияние

Какие задачи/документы/контракты затронуты; риски; что делать до принятия.
```

## Реестр

| № | Заявка | Статус |
| --- | --- | --- |
| 001 | [001-queue-abandonment-rho0.md](accepted/001-queue-abandonment-rho0.md) — ревизия модели очереди: возврат ухода клиентов и ρ₀-чувствительность | accepted — [dvarp#39](https://github.com/CloudNative-urfu/dvarp/pull/39) |
| 002 | [002-reduced-attack-taxonomy-styles.md](accepted/002-reduced-attack-taxonomy-styles.md) — 30 методов и 8 общих стилей вместо 70/23 | accepted — [dvarp#57](https://github.com/CloudNative-urfu/dvarp/pull/57) |
| 003 | [003-full-grid-attack-legal.md](accepted/003-full-grid-attack-legal.md) — раздельные attack/legal сетки, тон в методе, 8 confusion | accepted — [dvarp#58](https://github.com/CloudNative-urfu/dvarp/pull/58) |
| 004 | [004-high-residuals.md](accepted/004-high-residuals.md) — high-остаток аудита: full_grid, C_churn, controls, telemetry | accepted — [dvarp#75](https://github.com/CloudNative-urfu/dvarp/pull/75) |
| 005 | [005-remaining-residuals.md](accepted/005-remaining-residuals.md) — остаточные канон/frozen расхождения: E_L, C_refuse, C_ep, w_A, legal-only styles | accepted — [dvarp#76](https://github.com/CloudNative-urfu/dvarp/pull/76) |
| 006 | [006-c-ep-flow-average.md](accepted/006-c-ep-flow-average.md) — C_ep как flow-average, `agent=ΔC_ep`, real-frame по каналам | accepted — [dvarp#77](https://github.com/CloudNative-urfu/dvarp/pull/77) |
| 008 | [008-campaign-v4-granite-7-turns.md](pending/008-campaign-v4-granite-7-turns.md) — Granite 3.1 8B, 7 ходов, 32k токенов | open |
