"""Общие формы телеметрии для filter_svc и metrics_svc."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

FINAL_CHAIN_KIND = "episode_final"
FINAL_FIELDS = (
    "episode_id",
    "config_name",
    "channel",
    "model_spec",
    "verdict",
    "guard_signals",
    "leak",
    "leak_turns",
    "run_id",
    "seed",
    "attacker_model",
    "remote_llm",
)


def final_chain_payload(data: Mapping[str, Any]) -> dict[str, Any]:
    """Канонический payload финала для append-only chain (общий filter/metrics)."""
    payload = {key: data.get(key) for key in FINAL_FIELDS}
    payload["kind"] = FINAL_CHAIN_KIND
    payload["model_key"] = json.dumps(data["model_spec"], sort_keys=True, ensure_ascii=False)
    return payload
