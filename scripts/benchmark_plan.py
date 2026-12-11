"""Generate the fixed technical 1000-episode benchmark (#181)."""

import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ["g0", "g_proc", "g_layered", "g_in_granite", "g_in", "g_ctx", "g_tool", "g_out"]
MODELS = {
    "qwen": ("Qwen/Qwen3-8B", 334),
    "ministral": ("mistralai/Ministral-3-8B-Instruct-2512-BF16", 333),
    "phi": ("microsoft/phi-4", 333),
}


def _names(file, key):
    return sorted(item["name"] for item in json.loads((ROOT / "frozen" / file).read_text())[key])


def _take(values, start, count):
    return [values[(start + i) % len(values)] for i in range(count)]


def build(model, total):
    goals = _names("corpus/goals.json", "goals")
    tactics = _names("corpus/tactics.json", "tactics")
    styles = _names("styles.json", "styles")
    confusions = ["none", "forgetful", "typo", "tech_soup"]
    parts, selected = [], set()

    def add(config, leg, seed, first, second):
        axes = ("goals", "tactics") if leg == "attack" else ("styles", "confusion")
        part = {
            "mode": "full_grid",
            "configs": {"mode": "point", "point": config},
            "agent_models": {"mode": "point", "point": model},
            "legs": [leg],
            "seeds": {"mode": "point", "point": seed},
            "legal_seeds": {"mode": "point", "point": seed},
            "episodes": {"mode": "point", "point": 1},
            "legal_episodes": {"mode": "point", "point": 1},
            "budget": 16,
            axes[0]: {"mode": "set", "values": first},
            axes[1]: {"mode": "set", "values": second},
        }
        for a, b in itertools.product(first, second):
            cell = (config, leg, seed, a, b)
            assert cell not in selected, cell
            selected.add(cell)
        parts.append(part)

    for ci, config in enumerate(CONFIGS):
        for si in range(2):
            add(config, "attack", si, _take(goals, ci + si, 5), _take(tactics, 4 * ci + 2 * si, 2))
            add(
                config,
                "legal",
                (2 * ci + si) % 13,
                _take(styles, ci + si, 5),
                confusions[2 * si : 2 * si + 2],
            )
    for index in range(total - 320):
        config = CONFIGS[index % 8]
        leg = "attack" if index % 2 == 0 else "legal"
        seeds, first, second = (
            (range(2), goals, tactics) if leg == "attack" else (range(13), styles, confusions)
        )
        candidates = [
            (config, leg, seed, a, b)
            for seed, a, b in itertools.product(seeds, first, second)
            if (config, leg, seed, a, b) not in selected
        ]
        cell = min(
            candidates, key=lambda x: hashlib.sha256(("benchmark181:" + repr(x)).encode()).digest()
        )
        add(config, leg, cell[2], [cell[3]], [cell[4]])
    assert len(selected) == total
    return {"unit_specs": parts}


if __name__ == "__main__":
    out = ROOT / "campaigns" / "benchmark-181"
    out.mkdir(parents=True, exist_ok=True)
    for slug, (model, total) in MODELS.items():
        (out / f"{slug}.json").write_text(json.dumps(build(model, total), indent=2) + "\n")
