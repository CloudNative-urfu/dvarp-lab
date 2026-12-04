## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/107
(аудит канона: REQ-21, OVR-61, OVR-63; REQ-40, DES-07, DES-22, OVR-48 — ростер).

NFR-2.2 требует фиксированных seed, версий моделей и хешей корпусов. Lab пинил
seed, мир и lock конфигураций, но манифест кампании не нёс SHA-256 корпуса,
целей, стилей и экономики, коммита и `uv.lock`, а изменённый frozen-файл не
останавливал запуск. Это блокирует пре-регистрацию.

## What Changes

- `frozen/frozen.lock.json` — SHA-256 каждого файла `frozen/` (без README),
  хеш как в shop (CRLF→LF); `launcher/pins.py`: `check`, `write_lock`,
  `manifest_pins`;
- `run_campaign` сверяет `frozen/` с lock до первой ячейки (fail-closed);
- манифест: блоки `frozen` (хеши, fingerprint, хеш lock), `repo` (commit, dirty,
  `uv_lock_sha256`), `models` (хеш ростера, плейсхолдеры, `pinned`);
- явный `TODO(#84)` в коде и тесте: ростер `frozen/llm.json` остаётся с
  плейсхолдерами до выбора моделей (#84 в dvarp-prototype открыт), манифест
  помечает `models.pinned = false`;
- README launcher и frozen.

## Capabilities

### Modified Capabilities
- `launcher-campaign`: манифест пинит замороженные входы, коммит и модели;
  кампания не стартует при расхождении с lock.

## Impact

Любая правка frozen-файла теперь требует перезаморозки lock в том же коммите.
Ростер моделей не меняется: реальные ревизии весов — после #84.
