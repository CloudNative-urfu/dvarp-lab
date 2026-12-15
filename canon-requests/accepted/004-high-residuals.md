# 004. Закрытие high-остатка аудита канона

- **Дата:** 2026-12-08
- **Источник:** issue dvarp-lab#141, аудит `docs/kb/canon-drift-audit.md`
- **Статус:** accepted — канон ревизован PR https://github.com/CloudNative-urfu/dvarp/pull/75

## Что сделано в dvarp-lab

После #59/#74 закрыт high-остаток, который расходился с текущим lab:

- `docs/guardrails_requirements.md` FR-1.16: убран фиксированный `w_A = 0.5` paired-дизайна; `w_A` — измеренная доля attack-эпизодов в `full_grid` (целевой объём ≈0.5).
- `docs/kb/guardrails-research-design.md`: 30 методов, 8 legal-only стилей, 8 confusion, `full_grid`; `C_churn`/`P_abandon` вместо `C_Q/c_sla`; telemetry/SS contract приведён к `filter_svc`/`traffic_svc`; controls — один legal case × styles × confusion.
- `docs/guardrails-as-a-vector-of-attack.md`: 30 методов, `text` delivery, legal-only controls.
- `docs/paper/draft.md`: 30 методов, 8 legal-only стилей, `full_grid`, `C_churn`/`P_abandon`, один legal-case контроль.

## Какой канон устаревал

До правки оставались:

- `FR-1.16` — «лабовый микс `w_A = 0.5` (внутренний парный дизайн)»;
- `guardrails-research-design.md` — 70 методов / 23 стиля / paired, `C_Q`, `c_sla`, `K×S`, «уход клиентов не моделируется», telemetry рядом с ответом, legal arrivals в СС;
- `guardrails-as-a-vector-of-attack.md` — 70 методов, пять типов чистых контролей;
- `paper/draft.md` — 70 методов, 23 стиля, paired, старые queue/economic/controls формулировки.

## Предлагаемая правка

Привести перечисленные разделы к текущей реализации:

- attack: `full_grid`, 30 методов, тон в методе;
- legal: 8 legal-only стилей × 8 confusion, один фиксированный legal case;
- метрики: `w_A` измеренная, `C_churn` и `P_abandon`, без `C_Q/c_sla`;
- telemetry: `/turn` только текст, сырьё в `filter_svc`, `traffic_svc` читает БД напрямую.

## Влияние

- dvarp: `docs/guardrails_requirements.md`, `docs/kb/guardrails-research-design.md`, `docs/guardrails-as-a-vector-of-attack.md`, `docs/paper/draft.md`;
- dvarp-lab: `docs/kb/canon-drift-audit.md` — high-остаток отмечен закрытым;
- lab-код, `frozen/` и прогоны не менялись.
