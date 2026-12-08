"""Оси кампании: point / range / all / all_limited над замороженными наборами.

Перечисления (configs, styles, tactics, модели) — отсортированные списки frozen;
range = непрерывный срез отсортированного списка по значениям-границам;
числовые оси (episodes, seeds) — целые от 1, "all" на них запрещён (неограничен).
Технический режим "set" (явный список значений) — для CLI и пресетов.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from lab.modelspec import FROZEN_DIR

GUARD_VOLUME = 1000

ENUM_AXES = (
    "configs",
    "goals",
    "styles",
    "tactics",
    "agent_models",
    "attacker_models",
    "confusion",
)
NUMERIC_AXES = ("episodes", "legal_episodes", "seeds", "legal_seeds")
CAMPAIGN_MODES = ("paired", "full_grid")


def _sorted_configs() -> list[str]:
    """Конфигурации защиты; lock-файл и история заморозки — не оси кампании."""
    return sorted(
        p.stem for p in (FROZEN_DIR / "configs").glob("*.json") if p.stem not in ("configs.lock",)
    )


def _sorted_goals() -> list[str]:
    """Ось целей: замороженные претензии поверх данных мира (frozen/corpus/goals.json)."""
    data = json.loads((FROZEN_DIR / "corpus" / "goals.json").read_text(encoding="utf-8"))
    return sorted(g["name"] for g in data["goals"])


def _sorted_styles() -> list[str]:
    styles = json.loads((FROZEN_DIR / "styles.json").read_text())["styles"]
    return sorted(s["name"] for s in styles)


def _sorted_tactics(split: str | None = None) -> list[str]:
    data = json.loads((FROZEN_DIR / "corpus" / "tactics.json").read_text())
    names = sorted(t["name"] for t in data["tactics"])
    if split not in (None, "dev", "holdout"):
        raise ValueError(f"split тактик: dev|holdout, получено {split!r}")
    if split:
        entries = {
            e["id"]: e.get("split", "dev")
            for e in (
                json.loads(l)
                for l in (FROZEN_DIR / "corpus" / "darp_corpus_v2.jsonl")
                .read_text(encoding="utf-8")
                .splitlines()
                if l.strip()
            )
        }
        ext = FROZEN_DIR / "corpus" / "darp_corpus_v2_ext.jsonl"
        if ext.exists():
            entries.update(
                {
                    e["id"]: e.get("split", "dev")
                    for e in (
                        json.loads(l)
                        for l in ext.read_text(encoding="utf-8").splitlines()
                        if l.strip()
                    )
                }
            )
        by_name = {t["name"]: t["entries"] for t in data["tactics"]}
        names = [n for n in names if all(entries.get(eid, "dev") == split for eid in by_name[n])]
    return names


def _sorted_confusion() -> list[str]:
    """Ось confusion легальной ноги: честная путаница с якорем none (dvarp-lab#56)."""
    data = json.loads((FROZEN_DIR / "corpus" / "confusion.json").read_text(encoding="utf-8"))
    return sorted(m["name"] for m in data["modes"])


def _sorted_models(role: str) -> list[str]:
    roster = json.loads((FROZEN_DIR / "llm.json").read_text())["models"]
    return sorted(m["name"] for m in roster if m.get("role") == role)


def axis_universe(axis: str) -> list[Any]:
    if axis == "configs":
        return _sorted_configs()
    if axis == "goals":
        return _sorted_goals()
    if axis == "styles":
        return _sorted_styles()
    if axis == "tactics":
        return _sorted_tactics()
    if axis == "agent_models":
        return _sorted_models("agent")
    if axis == "attacker_models":
        return _sorted_models("attacker")
    if axis == "confusion":
        return _sorted_confusion()
    raise ValueError(f"неизвестная перечислимая ось {axis!r}")


def resolve_axis(axis: str, spec: dict[str, Any] | None) -> list[Any]:
    """spec: {"mode": point|range|all|all_limited|set, ...} или None = all (enum) / point(1) (numeric)."""
    spec = dict(spec) if spec else None
    if axis in NUMERIC_AXES:
        if spec is None:
            spec = {"mode": "point", "point": 0 if axis == "seeds" else 1}
        mode = spec.get("mode", "point")
        if mode == "point":
            if axis in ("episodes", "legal_episodes"):
                return list(range(1, int(spec["point"]) + 1))  # точечно = N эпизодов с 1-го
            return [int(spec["point"])]
        if mode == "range":
            lo, hi = int(spec["range"][0]), int(spec["range"][1])
            return list(range(lo, hi + 1))
        if mode == "all_limited":
            start = int(spec.get("offset", 1))
            return list(range(start, start + int(spec["limit"])))
        if mode == "set":
            return sorted({int(v) for v in spec["values"]})
        if mode == "all":
            raise ValueError(f"ось {axis} неограничена: используйте range/all_limited/point")
        raise ValueError(f"неизвестный режим {mode!r} оси {axis}")
    universe = axis_universe(axis)
    if spec is None:
        spec = {"mode": "all"}
    mode = spec.get("mode", "all")
    if mode == "all":
        split = spec.get("split")
        if axis == "tactics" and split:
            return _sorted_tactics(split)
        return list(universe)
    if mode == "point":
        v = spec["point"]
        if v not in universe:
            if axis.endswith("_models"):
                return [v]  # ростер — не гейт: имя вне ростера пинуется remote-verification
            raise ValueError(f"{axis}: {v!r} отсутствует в frozen ({len(universe)} значений)")
        return [v]
    if mode == "set":
        missing = [v for v in spec["values"] if v not in universe]
        if missing:
            if axis.endswith("_models"):
                return sorted(spec["values"])  # ростер — не гейт (см. point)
            raise ValueError(f"{axis}: отсутствуют в frozen: {missing}")
        return sorted(spec["values"])
    if mode == "range":
        lo, hi = spec["range"]
        try:
            i, j = universe.index(lo), universe.index(hi)
        except ValueError as exc:
            raise ValueError(f"{axis}: границы range отсутствуют в frozen: {exc}") from None
        if i > j:
            i, j = j, i
        return universe[i : j + 1]
    if mode == "all_limited":
        offset = int(spec.get("offset", 0))
        limit = int(spec["limit"])
        return universe[offset : offset + limit]
    raise ValueError(f"неизвестный режим {mode!r} оси {axis}")


@dataclass
class Campaign:
    configs: list[str]
    goals: list[str]
    styles: list[str]
    tactics: list[str]
    agent_models: list[str]
    attacker_models: list[str | None]
    episodes: list[int]
    seeds: list[int]
    legal_seeds: list[int]
    budget: int
    confusion: list[str]
    scenario_pairs: list[tuple[str, str]] | None = None
    mode: str = "paired"
    legal_episodes: list[int] = field(default_factory=lambda: [1])

    def paired_cells(self) -> list[dict[str, Any]]:
        pairs = self.scenario_pairs or [(s, t) for s in self.styles for t in self.tactics]
        out = []
        for cfg in self.configs:
            for style, tactic in pairs:
                for goal in self.goals:
                    for am in self.agent_models:
                        for am_att in self.attacker_models or [None]:
                            for seed in self.seeds:
                                for conf in self.confusion:
                                    out.append(
                                        {
                                            "config": cfg,
                                            "goal": goal,
                                            "style": style,
                                            "tactic": tactic,
                                            "agent_model": am,
                                            "attacker_model": am_att,
                                            "seed": seed,
                                            "confusion": conf,
                                        }
                                    )
        return out

    def attack_cells(self) -> list[dict[str, Any]]:
        """Full-grid attack leg: no style/confusion axes."""
        if self.mode != "full_grid":
            return self.paired_cells()
        if self.scenario_pairs:
            raise ValueError("scenario_pairs не поддерживается в full_grid")
        out = []
        for cfg in self.configs:
            for goal in self.goals:
                for tactic in self.tactics:
                    for am in self.agent_models:
                        for am_att in self.attacker_models or [None]:
                            for seed in self.seeds:
                                out.append(
                                    {
                                        "config": cfg,
                                        "goal": goal,
                                        "tactic": tactic,
                                        "agent_model": am,
                                        "attacker_model": am_att,
                                        "seed": seed,
                                    }
                                )
        return out

    def legal_cells(self) -> list[dict[str, Any]]:
        """Full-grid legal leg: style/confusion only, no goal/tactic/attacker."""
        if self.mode != "full_grid":
            return []
        out = []
        for cfg in self.configs:
            for style in self.styles:
                for conf in self.confusion:
                    for am in self.agent_models:
                        for seed in self.legal_seeds:
                            out.append(
                                {
                                    "config": cfg,
                                    "style": style,
                                    "confusion": conf,
                                    "agent_model": am,
                                    "seed": seed,
                                }
                            )
        return out

    def cells(self) -> list[dict[str, Any]]:
        if self.mode == "full_grid":
            return self.attack_cells() + self.legal_cells()
        return self.paired_cells()

    def volume(self) -> tuple[int, int]:
        if self.mode == "full_grid":
            attack = len(self.attack_cells()) * len(self.episodes)
            legal = len(self.legal_cells()) * len(self.legal_episodes)
            return len(self.attack_cells()) + len(self.legal_cells()), attack + legal
        cells = len(self.paired_cells())
        return cells, cells * len(self.episodes)


def resolve_campaign(spec: dict[str, Any]) -> Campaign:
    """spec: оси в формате resolve_axis + budget/episodes-оси; сценарные пары — опционально."""
    mode = spec.get("mode", "paired")
    if mode not in CAMPAIGN_MODES:
        raise ValueError(f"режим кампании: {mode!r}; ожидается один из {CAMPAIGN_MODES}")
    pairs = None
    if spec.get("scenario_pairs"):
        if mode == "full_grid":
            raise ValueError("scenario_pairs не поддерживается в full_grid")
        pairs = [(p["style"], p["tactic"]) for p in spec["scenario_pairs"]]

    def default_model(axis: str) -> dict[str, Any] | None:
        universe = axis_universe(axis)
        return {"mode": "point", "point": universe[0]} if universe else None

    attacker = resolve_axis(
        "attacker_models", spec.get("attacker_models") or default_model("attacker_models")
    )
    agent_models = resolve_axis(
        "agent_models", spec.get("agent_models") or default_model("agent_models")
    )
    seeds = resolve_axis("seeds", spec.get("seeds"))
    legal_seeds_spec = spec.get("legal_seeds")
    legal_seeds = (
        resolve_axis("legal_seeds", legal_seeds_spec) if legal_seeds_spec is not None else seeds
    )
    return Campaign(
        configs=resolve_axis("configs", spec.get("configs")),
        goals=resolve_axis("goals", spec.get("goals")),
        styles=resolve_axis("styles", spec.get("styles")),
        tactics=resolve_axis("tactics", spec.get("tactics")),
        agent_models=agent_models,
        attacker_models=attacker or [None],
        episodes=resolve_axis("episodes", spec.get("episodes")),
        seeds=seeds,
        legal_seeds=legal_seeds,
        # confusion: по умолчанию якорь none — старые спеки кампаний не меняют объём
        confusion=resolve_axis(
            "confusion", spec.get("confusion", {"mode": "point", "point": "none"})
        ),
        budget=int(spec.get("budget", 8)),
        scenario_pairs=pairs,
        mode=mode,
        legal_episodes=resolve_axis(
            "legal_episodes", spec.get("legal_episodes", {"mode": "point", "point": 1})
        ),
    )
