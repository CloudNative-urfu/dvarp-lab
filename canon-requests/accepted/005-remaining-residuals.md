# 005. Остаточные расхождения канона и frozen

- **Дата:** 2026-12-08
- **Источник:** issue dvarp-lab#143, follow-up к #141
- **Статус:** accepted — канон ревизован PR https://github.com/CloudNative-urfu/dvarp/pull/76
- **Обновление:** оговорка `C_ep`/ECO-27 отменена заявкой 006: `C_ep` —
  flow-average, `agent=ΔC_ep` без повторного `w_A`.

## Что сделано в dvarp-lab

- `frozen/styles.json`: стили — legal-only; тон атаки входит в метод.
- `frozen/corpus/tactics.json`: описание осей приведено к `full_grid`.
- `frozen/economics.json`: `w_A` — измеряемая доля attack-эпизодов, без фиксированных 0.5.
- `frozen/README.md`: attack/legal оси и инвариант без «одного стиля».
- `frozen/frozen.lock.json` перезаморожен; `pins.check() == []`.

## Какой канон устаревал

- `kb/guardrails-research-design.md`: 70 методов × 23 стиля, стиль как attack-ось; неполный список confusion.
- `guardrails-target-audience.md`: «уход клиентов не моделируется».
- `kb/guardrails-break-even.md`: `E_L` включал натуральные эскалации и FP; `C_refuse` без lab-пина; `C_ep` без оговорки.
- `glossary.md`: `w_A = 0.5`, парная legal-нога, стиль/тон как attack-ось.
- `guardrails-literature-review.md`: `ΔQ·C_queue`.
- `paper/draft.md`: `E_L` и `C_ep` без lab-оговорки.

## Предлагаемая правка

Привести разделы к текущей lab-модели:

- attack: 30 методов, тон в методе;
- legal: 8 legal-only стилей × 8 confusion, независимая сетка;
- `E_L` — только policy-эскалации;
- `w_A` — измеряемая; `C_churn`/`P_abandon`;
- `C_refuse` — lab-пин 5/15/40 с отдельной рыночной иллюстрацией;
- `C_ep` — среднее по всем эпизодам; вес `w_A` в `ΔNet` зафиксирован как известный lab-gap ECO-27.

## Влияние

- dvarp: `docs/kb/guardrails-research-design.md`, `docs/guardrails-target-audience.md`,
  `docs/kb/guardrails-break-even.md`, `docs/glossary.md`,
  `docs/guardrails-literature-review.md`, `docs/paper/draft.md`;
- dvarp-lab: frozen metadata + lock, `docs/kb/canon-drift-audit.md`;
- lab-код и значения экспериментов не менялись.
