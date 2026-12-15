# 006. C_ep: flow-average agent cost

- **Дата:** 2026-12-08
- **Источник:** issue dvarp-lab#143, reopen ECO-27
- **Статус:** accepted — канон ревизован PR https://github.com/CloudNative-urfu/dvarp/pull/77

## Что сделано в dvarp-lab

- `C_ep` — средняя стоимость агента защищаемой стороны на эпизод смешанного
  потока: `C_ep = w_A·C_ep_attack + w_L·C_ep_legal`.
- В lab-frame `ΔNet` член стоимости агента — `ΔC_ep` без повторного `w_A`.
- В real-frame тот же член — `p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`.
- `C_ep_attack` и `C_ep_legal` публикуются как диагностические метрики.
- `attack_service` в terms переименован в `agent_cost`; значения `frozen/` не менялись.

## Какой канон устаревал

- `kb/guardrails-break-even.md`: `− w_A·(C_ep(g) − C_ep(g0))` при `C_ep`,
  уже усреднённом по всему потоку; real-frame масштабировал `attack_service`
  на `p_att/w_A`.
- `kb/guardrails-research-design.md`: `C_ep` был помечен как lab-gap ECO-27,
  хотя это ошибка формулы, а не выбор семантики.
- `paper/draft.md`: та же двойная свёртка `w_A`.
- `glossary.md`: `C_ep` без channel breakdown.

## Предлагаемая правка

- `C_ep` — flow-average; `ΔC_ep` входит в `ΔNet` без веса.
- `C_ep_attack`/`C_ep_legal` — раздельные средние для real-frame.
- real-frame: `p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`.
- Убрать формулировку «known lab-gap ECO-27»; это исправленная формула.

## Влияние

- dvarp: `docs/kb/guardrails-break-even.md`,
  `docs/kb/guardrails-research-design.md`, `docs/paper/draft.md`,
  `docs/glossary.md`;
- dvarp-lab: `services/metrics/{extract,formulas,app}.py`,
  `services/metrics/README.md`, `docs/api.md`, `docs/kb/canon-drift-audit.md`;
- сырые данные и `frozen/` не меняются; метрики пересчитываются из сохранённых
  `raw.events`.
