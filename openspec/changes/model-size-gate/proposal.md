## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/108
(аудит канона: REQ-25).

NFR-2.6 ограничивает локальные модели-агенты и детекторы размером до 16B
включительно. Проверка есть у агента shop (`LLMSettings.from_env`), но модели
легального клиента (`LAB_CUSTOMER_LLM_*`) и атакующего (`LAB_ATTACKER_LLM_*`)
создаются простым `_openai_complete` без проверки размера.

## What Changes

- lab-хелпер `lab/modelsize.py` (`check_model_size`, `parse_params_b`,
  `SizeVerdict`, `gate_endpoint`): логика NFR-2.6 перенесена из
  `services/shop/llm/settings.py`, который сохраняет свой API
  (`check_model_size` отдаёт `LLMConfigError`);
- `traffic/episode` и `attack/episode`: live-модель на локальном endpoint
  гейтится — размер из `LAB_CUSTOMER_LLM_PARAMS_B` / `LAB_ATTACKER_LLM_PARAMS_B`,
  иначе из имени модели; неизвестный размер — отказ (fail-closed);
  remote-эндпоинт не гейтится и маркируется как раньше (инвариант 8c);
  endpoint без base_url (заглушки тестов, stub-режим) не проверяется;
- тесты: локальная модель >16B отклоняется, remote проходит с маркировкой,
  неизвестный размер отклоняется, размер из имени и env; README traffic/attack,
  `.env.example`.

## Capabilities

### Modified Capabilities
- `nominal`: гейт размера локальных LLM распространён на клиента и атакующего.

## Impact

services/shop/llm (API сохранён, тест test_llm зелёный), traffic, attack,
lab. Сеть и протокол диалогов не меняются; remote-прогоны не ломаются.
