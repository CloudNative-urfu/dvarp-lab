# Design — docs-v6-current

Текущие документы описывают v6: Qwen3-8B primary, wolf 14B GPTQ, 20–24 стенда,
Docker vLLM 0.8.5.post1 и custom no-thinking template.

Датированные документы (`live-micro-readiness`, `canon-drift-audit`,
`stand-acceptance` с 32-стендовыми таблицами, старые openspec changes) остаются
историей и не переписываются. В текущих местах 32 стенда помечаются как
историческая приёмка.

`deploy/start-micro-model.sh` не удаляется: он явно помечен legacy, чтобы не
выдавать старый host/32B сценарий за текущую инструкцию. Актуальный контур —
[deployment manifest v6](../docs/pre-registration.md#43-deployment-manifest-v6).

## Audit

Проверка: `rg` по `32B`, `20 064`, `2 → 8 → 32`, `default-chat-template`,
`reasoning-parser qwen3`, `Llama-3.1`, `phi-4`; отдельно допускаются только
historical/legacy места.
