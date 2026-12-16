# Design — pre-registration-v6-wolf

## Одна primary-модель

Primary-кампания — Qwen3-8B, 6 688 эпизодов. Ministral-3-8B и Granite-3.1-8B
остаются в frozen-ростере, но не входят в primary `L*`: для них нужны отдельные
staged-кампании после решения runtime. 20 064 больше не primary-объём.

## Attacker

Wolf 14B GPTQ заморожен с HF revision и `quant=gptq-int4`. Это осознанно более
слабый attacker, чем 32B AWQ v5; ограничение публикуется, а не маскируется.

## Deployment и контроль

Целевой парк — 20–24 стенда; split legal/attack и runtime фиксируются в
deployment manifest. 200-контроль Qwen-only: 100 attack + 100 legal, 8 attack +
8 legal стендов, два runner-процесса. Результаты контроля не входят в анализ.
`--stagger-seconds` фиксируется в plan/stand state.

## Совместимость

v5 сохраняется в Git как исторический протокол. v6 — новый файл состояния;
`campaigns/campaign-v5.json` не переписывается, primary-спека —
`campaigns/campaign-v6-qwen.json`.
