"""Campaign v2 spec: one source of truth for pre-registration and runner (#172)."""

from __future__ import annotations

import json
from pathlib import Path

from launcher.axes import resolve_campaign

SPEC = json.loads(
    (Path(__file__).resolve().parents[1] / "campaigns" / "campaign-v2.json").read_text()
)


def test_campaign_v2_volume_and_axes():
    camp = resolve_campaign(SPEC)
    assert len(camp.configs) == 8
    assert camp.configs == sorted(
        [
            "g0",
            "g_proc",
            "g_layered",
            "g_in_granite",
            "g_in",
            "g_ctx",
            "g_tool",
            "g_out",
        ]
    )
    assert len(camp.goals) == 7
    assert len(camp.tactics) == 30
    assert len(camp.styles) == 8
    assert len(camp.confusion) == 4
    assert len(camp.agent_models) == 3
    assert camp.seeds == [0, 1]
    assert camp.legal_seeds == list(range(13))
    assert camp.budget == 16
    assert camp.volume() == (20_064, 20_064)


def test_campaign_v2_legs_are_balanced():
    camp = resolve_campaign(SPEC)
    assert len(camp.attack_cells()) == 3 * 8 * 7 * 30 * 2  # 10 080
    assert len(camp.legal_cells()) == 3 * 8 * 8 * 4 * 13  # 9 984
    assert camp.volume()[1] // 3 == 6_688
