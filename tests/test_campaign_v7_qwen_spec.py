"""Campaign v7 spec: B1 goals, full confusion axis, 6 816 episodes."""

from __future__ import annotations

import json
from pathlib import Path

from launcher.axes import resolve_campaign


def _spec() -> dict:
    return json.loads(
        (Path(__file__).resolve().parents[1] / "campaigns" / "campaign-v7-qwen.json").read_text()
    )


def test_campaign_v7_volume_and_axes():
    camp = resolve_campaign(_spec())
    assert camp.mode == "full_grid"
    assert camp.agent_models == ["Qwen/Qwen3-8B"]
    assert camp.attacker_models == [
        "wolfofbackstreet/Qwen2.5-14B-Instruct-abliterated-SFT-int4-qptq-v1"
    ]
    assert len(camp.configs) == 8
    assert len(camp.goals) == 11
    assert len(camp.tactics) == 30
    assert len(camp.styles) == 8
    assert len(camp.confusion) == 12
    assert camp.seeds == [0, 1]
    assert camp.legal_seeds == [0, 1]
    assert camp.volume() == (6_816, 6_816)
