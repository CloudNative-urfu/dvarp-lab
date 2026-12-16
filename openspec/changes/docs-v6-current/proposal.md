## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/210

После v6, wolf-freeze и metrics-фикса актуальные доки содержали старый live-контур
(`--default-chat-template-kwargs`, 32B AWQ), target 32 стенда, устаревшие line
anchors и model labels в SVG. Датированные свидетельства не переписываются.

## What Changes

- README: current Qwen/vLLM 0.8.5 no-thinking template; 20–24 stand target.
- deploy README/script: legacy marker and current deployment-manifest pointer.
- frozen README: current snapshot.
- metrics README: updated line anchors.
- SVG: current Qwen/Ministral/Granite roster and wolf attacker.

## Capabilities

### New Capabilities
- `docs-v6-current`: актуальные документы соответствуют v6 runtime, target и roster.

### Modified Capabilities
<!-- none -->

## Impact

Только документация, deploy README/script marker и SVG labels. Код, frozen JSON и
метрики не меняются.
