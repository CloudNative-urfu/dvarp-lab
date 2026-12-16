## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/205

v5 замораживает 32B AWQ attacker и primary-объём 20 064 на трёх моделях. Рабочий контур — Qwen3-8B primary 6 688 эпизодов с 14B GPTQ wolf; Ministral/Granite требуют отдельного runtime. Нужно до официальной кампании осознанно перезаморозить attacker и зафиксировать one-model primary со staged-расширением.

Blocked by #204: v6 ссылается на commit с `--stagger-seconds`.

## What Changes

- `frozen/llm.json`: attacker → wolf 14B GPTQ, revision с `quant=gptq-int4`; `frozen.lock.json` пересчитан.
- `frozen/README.md`: attacker 14B GPTQ, слабее 32B AWQ.
- `docs/pre-registration.md` → v6: Qwen primary 6 688; secondary Ministral/Granite отдельно без пулинга; wolf deviation; deployment manifest; 200-control Qwen-only.
- `docs/pre-registration-plan.md` → v6: 20–24 стенда; 200-control (8 attack + 8 legal стендов); primary Qwen, secondary позже.
- `campaigns/campaign-v6-qwen.json`: 6 688 эпизодов, Qwen + wolf.
- `tests/test_campaign_v6_qwen_spec.py` и проверка frozen attacker.
- README/docs ссылки.

## Capabilities

### New Capabilities
- `pre-registration-v6`: one-model Qwen primary, wolf attacker и staged secondary.

### Modified Capabilities
<!-- none -->

## Impact

`frozen/`, `docs/pre-registration*.md`, `campaigns/`, README, tests. Код сервисов и метрик не меняется. Серверный прогон на старом frozen не обновляется до завершения и merge.
