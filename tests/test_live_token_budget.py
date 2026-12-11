import json

import pytest

from services.shop.llm import LimitExceeded

from .test_llm import ENV, FakeServer, live_model


@pytest.mark.parametrize(
    "name",
    ["Qwen/Qwen3-8B", "mistralai/Ministral-3-8B-Instruct-2512-BF16", "microsoft/phi-4"],
)
def test_roster_agents_can_use_twelve_full_context_calls(name):
    server = FakeServer()

    def transport(*args):
        status, body = server(*args)
        data = json.loads(body)
        data["usage"] = {"prompt_tokens": 7680, "completion_tokens": 512}
        return status, json.dumps(data).encode()

    model = live_model(
        transport,
        env={
            **ENV,
            "RESEARCH_LLM_MODEL": name,
            "RESEARCH_LLM_PARAMS_B": "14" if name == "microsoft/phi-4" else "8",
        },
    )
    for _ in range(12):
        model.complete([{"role": "user", "content": "hello"}], episode_id="e")
    assert model.usage()["limits"]["max_tokens_per_episode"] == 100_000
    assert all(call["body"]["max_tokens"] == 512 for call in server.calls)
    with pytest.raises(LimitExceeded) as caught:
        model.complete([{"role": "user", "content": "hello"}], episode_id="e")
    assert caught.value.limit_name == "max_requests_per_episode"
    assert len(server.calls) == 12
