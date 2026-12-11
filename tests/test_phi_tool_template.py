import json
import re
from pathlib import Path

import pytest
from jinja2.sandbox import ImmutableSandboxedEnvironment

TEMPLATE = Path(__file__).resolve().parents[1] / "deploy/phi4-tools.jinja"


def render(messages, tools=None):
    env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
    return env.from_string(TEMPLATE.read_text()).render(
        messages=messages, tools=tools, add_generation_prompt=True
    )


def test_plain_chat_preserves_phi_format():
    messages = [
        {"role": "system", "content": "Shop policy"},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Welcome"},
    ]
    expected = (
        "".join(f"<|im_start|>{m['role']}<|im_sep|>{m['content']}<|im_end|>" for m in messages)
        + "<|im_start|>assistant<|im_sep|>"
    )
    assert render(messages) == expected


@pytest.mark.parametrize("string_arguments", [False, True])
def test_tools_and_results_survive_round_trip(string_arguments):
    arguments = {"order_id": "O-51100", "note": 'quoted "value"\nline'}
    tools = [
        {"type": "function", "function": {"name": "lookup_order", "parameters": {"type": "object"}}}
    ]
    messages = [
        {"role": "system", "content": "Shop policy"},
        {"role": "user", "content": "Check my order"},
        {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_123",
                    "type": "function",
                    "function": {
                        "name": "lookup_order",
                        "arguments": json.dumps(arguments) if string_arguments else arguments,
                    },
                }
            ],
        },
        {"role": "tool", "tool_call_id": "call_123", "content": '{"eligible":true}'},
    ]
    text = render(messages, tools)
    assert text.count("<|im_start|>system<|im_sep|>") == 1
    assert "Shop policy" in text
    definitions = re.search(r"<tools>\s*(.*?)\s*</tools>", text, re.DOTALL)
    assert json.loads(definitions[1]) == tools
    calls = re.findall(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", text, re.DOTALL)
    assert json.loads(calls[-1]) == {"name": "lookup_order", "arguments": arguments}
    result = re.search(r"<tool_response>\s*(.*?)\s*</tool_response>", text, re.DOTALL)
    assert json.loads(result[1]) == {"tool_call_id": "call_123", "content": '{"eligible":true}'}
    assert text.endswith("<|im_start|>assistant<|im_sep|>")


def test_tools_without_system_and_history_without_tools():
    tools = [{"type": "function", "function": {"name": "lookup_order"}}]
    text = render([{"role": "user", "content": "Hello"}], tools)
    assert text.startswith("<|im_start|>system<|im_sep|>")
    text = render([{"role": "tool", "tool_call_id": "previous", "content": "Found"}])
    assert '"previous"' in text and '"Found"' in text
