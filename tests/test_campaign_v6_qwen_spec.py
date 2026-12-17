"""Campaign v6 spec (historical) under the updated frozen registry; v7 is primary."""

from __future__ import annotations

import json
from pathlib import Path

from launcher.axes import resolve_campaign


def _spec() -> dict:
    return json.loads(
        (Path(__file__).resolve().parents[1] / "campaigns" / "campaign-v6-qwen.json").read_text()
    )


def test_campaign_v6_volume_and_axes():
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
    assert camp.confusion == ["forgetful", "none", "tech_soup", "typo"]
    assert camp.seeds == [0, 1]
    assert camp.legal_seeds == list(range(13))
    assert camp.volume() == (8_608, 8_608)
