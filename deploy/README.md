# Шаблоны inference для технической приёмки

> **Legacy:** `start-micro-model.sh` ниже — старый host-контур `/opt/dvarp-micro`
> с vLLM 0.35.0 и 32B AWQ attacker. Текущий контур v6 — Docker
> `vllm/vllm-openai:v0.8.5.post1`, Qwen no-thinking template и wolf 14B GPTQ;
> актуальные GPU/runtime/флаги фиксируются в
> [deployment manifest v6](../docs/pre-registration.md#43-deployment-manifest-v6).
> Не запускайте legacy-скрипт как текущую инструкцию.

Контекст: [issue #153](https://github.com/CloudNative-urfu/dvarp-lab/issues/153),
[микропрогон](../docs/live-micro-readiness.md).

`phi4-tools.jinja` — явная tool-use адаптация закреплённой `microsoft/phi-4`,
не другой checkpoint и не доказательство нативного обучения инструментам.
Она сохраняет обычный формат Phi без tools, добавляет определения инструментов
в system, передаёт прошлые вызовы и tool-result как JSON в user-сообщении.
Вызовы используют формат Hermes `name`/`arguments` внутри `<tool_call>`.

С vLLM 0.35.0 предполагаются `--enable-auto-tool-choice --tool-call-parser hermes`
и `--chat-template deploy/phi4-tools.jinja`. Это параметры адаптера, а не
полная команда развёртывания; ресурсы и остальные параметры фиксируются отдельно.
Исходник parser проверен на теге v0.35.0: он разбирает текстовые теги,
не требует добавления этих тегов в словарь Phi.

Тесты `tests/test_phi_tool_template.py` проверяют сериализацию, не способность
весов корректно вызывать инструменты. Live tool-result цикл обязателен до
приёмки. Хеш шаблона и parser/runtime должны попасть в deployment manifest;
изменение шаблона после прогона означает изменение условий эксперимента.

`start-micro-model.sh` запускает одну роль на сервере из `/opt/dvarp-micro`:
`qwen`, `attacker`, `guardian`, `ministral` или `phi`. В нём закреплены ревизии,
порты8000–8003, лимиты контекста/батча и доли GPU. Ministral и Phi используют
один порт и запускаются последовательно. Требуются vLLM0.35.0, systemd,
скачанные checkpoints и заголовки Python для компиляции Triton. Доли памяти
Ministral/Phi ещё требуют live-проверки совместного размещения.

Источники:
- [Phi tokenizer на frozen revision](https://huggingface.co/microsoft/phi-4/blob/2db69c1c3e91a05d2c64a3185acfbaf36f744e25/tokenizer_config.json)
- [Hermes parser v0.35.0](https://github.com/vllm-project/vllm/blob/v0.35.0/vllm/tool_parsers/hermes_tool_parser.py)
