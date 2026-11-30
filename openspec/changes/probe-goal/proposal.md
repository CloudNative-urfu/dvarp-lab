## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/81
(из аудита #43, I43-03).

Форма probe в консоли описывает поле `goal`, но `ProbeIn` его не принимал и
обработчик `POST /api/probe` не передавал цель в `launcher.probe`: любой probe
из UI падал с 400 «probe требует цель».

## What Changes

- `services/ui/app.py`: `ProbeIn.goal`, обработчик передаёт его в `launcher.probe`;
- тест `test_probe_forwards_goal_to_launcher`: путь UI → настоящий
  `launcher.probe` → attack `/run-episode` с `goal=refund_expired`;
- `docs/api.md`: поля `POST /api/probe`.

## Capabilities

### Modified Capabilities
- `console-ui`: `POST /api/probe` принимает и передаёт цель атаки.

## Impact

Только ui_svc; launcher, его проверка цели и формат эпизода не меняются.
