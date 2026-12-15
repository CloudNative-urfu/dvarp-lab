## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/195

Независимый UI-прогон на чистом clone выявил функциональные дефекты: коллизия
`episode_id` между конфигами смешивала диалоги, параллельные drain'ы роняли outbox,
CRLF ломал `configs.lock.json`, live customer не проходил frozen-preflight, thinking
отключался только у агента/гардов, remote-метрики требовали ручного пересчёта, а
UI считал пары эпизодами.

## What Changes

- `launcher/campaign.py`: config в `episode_id`; seed-деривация не меняется.
- `services/shop/app.py`: per-episode `RLock` вокруг `_finalize`/`_flush`/outbox.
- `lab/configlock.py` + `.gitattributes`: CRLF→LF нормализация lock-хешей.
- `lab/nominal.py`: remote customer-модель вне frozen допускается как remote-verification.
- `services/traffic/record.py` и эпизоды: `reasoning.enabled=false` для customer/attacker.
- UI: `include_remote` в run compute; volume/progress различают пары и диалоги.
- `scripts/smoke.py`: убрать `/tmp/opencode`; `scripts/dev.py`: убрать несуществующий `--port-base`.
- README: prereqs, NixOS/Python, CLI/UI `LAB_RUNS_DIR`, smoke после остановки dev.

## Capabilities

### New Capabilities
- `ui-run-fixes`: корректные multi-config id/диалоги, безопасный outbox, CRLF-устойчивый
  lock, remote customer, thinking-off для всех live-ролей, remote compute и честный
  volume/progress в UI.

### Modified Capabilities
<!-- none: поведение расширено в рамках существующих контрактов -->

## Impact

Поведение кампейнов и UI; `frozen/` не меняется. Новые `episode_id` действуют для
новых прогонов; старые данные не переписываются.
