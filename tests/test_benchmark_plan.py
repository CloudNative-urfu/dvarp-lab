import itertools
from collections import Counter

from scripts.benchmark_plan import CONFIGS, MODELS, build
from scripts.stands import plan_units


def test_fixed_benchmark_volume_coverage_uniqueness_and_load():
    total = 0
    for model, count in MODELS.values():
        spec = build(model, count)
        assert spec == build(model, count)
        units = plan_units(spec, 32, "bench")
        assert sum(u["episodes"] for u in units) == count
        loads = [sum(u["episodes"] for u in units if u["stand"] == i) for i in range(32)]
        assert min(loads) == 10 and max(loads) == 11
        cells, coverage = [], Counter()
        goals, tactics, styles, confusions = set(), set(), set(), set()
        for part in spec["unit_specs"]:
            config = part["configs"]["point"]
            leg = part["legs"][0]
            seed = part["seeds"]["point"]
            axes = ("goals", "tactics") if leg == "attack" else ("styles", "confusion")
            first, second = (part[axis]["values"] for axis in axes)
            for a, b in itertools.product(first, second):
                cells.append((config, leg, seed, a, b))
                coverage[config, leg] += 1
            if leg == "attack":
                goals.update(first)
                tactics.update(second)
            else:
                styles.update(first)
                confusions.update(second)
        assert len(cells) == len(set(cells)) == count
        assert all(coverage[cfg, leg] >= 20 for cfg in CONFIGS for leg in ("attack", "legal"))
        assert (len(goals), len(tactics), len(styles), len(confusions)) == (7, 30, 8, 4)
        total += count
    assert total == 1000


def test_eight_stands_preserve_all_benchmark_units():
    for model, count in MODELS.values():
        spec = build(model, count)
        original = plan_units(spec, 32, "bench")
        reduced = plan_units(spec, 8, "bench")
        for unit in original + reduced:
            unit["spec"].pop("stand_id")
        assert [{k: v for k, v in u.items() if k != "stand"} for u in original] == [
            {k: v for k, v in u.items() if k != "stand"} for u in reduced
        ]
        loads = [sum(u["episodes"] for u in reduced if u["stand"] == i) for i in range(8)]
        assert sum(loads) == count
        assert min(loads) == 41 and max(loads) == 42
