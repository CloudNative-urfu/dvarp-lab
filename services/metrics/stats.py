"""Статистический слой метрик (issue #114, ECO-70 / ECO-81 / OVR-59).

Риск V9 и pre-registration §8: power analysis, bootstrap по повторам
прогона-микса (фиксированные seed'ы, парная структура g/g0 сохраняется),
поправки на множественные сравнения Holm/BH, эффекты с CI и порог
практической значимости. Чистые функции без HTTP; константы плана
фиксируются здесь и меняются только осознанно (pre-registration).

Ограничения (не решаются этим issue): независимость эпизодов внутри
сид-группы не проверяется автоматически — число независимых сценариев
(цели × методы × тоны) публикуется отдельно как `n_scenarios`; обрезка
хвоста телеметрии — см. гейт цепочки (#113).
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from statistics import NormalDist
from typing import Any

# План статистики (pre-registration §8) — осознанные константы, не подгонка.
STAT_ALPHA = 0.05
STAT_POWER = 0.8
STAT_DELTA_MIN = 0.1  # порог практической значимости доли (10 п.п.)
STAT_BOOTSTRAP_N = 1000
STAT_BOOTSTRAP_SEED = 0  # детерминизм: ресемплинг фиксирован сидом плана
STAT_CI_LEVEL = 0.95

Z_ALPHA = NormalDist().inv_cdf(1 - STAT_ALPHA / 2)  # двусторонний квантиль при α
Z_POWER = NormalDist().inv_cdf(STAT_POWER)  # квантиль при мощности


def two_proportion_z(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    """Двухпропорционный z-тест: (z, двустороннее p); z с объединённой дисперсией."""
    if n1 <= 0 or n2 <= 0:
        return 0.0, 1.0
    p1, p2 = k1 / n1, k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    den = pooled * (1 - pooled) * (1 / n1 + 1 / n2)
    if den <= 0:
        z = 0.0 if abs(p1 - p2) < 1e-12 else math.inf
    else:
        z = (p1 - p2) / math.sqrt(den)
    p = math.erfc(abs(z) / math.sqrt(2.0)) if math.isfinite(z) else 0.0
    return z, min(1.0, p)


def _holm(pvals: Sequence[float]) -> list[float]:
    """Holm step-down: p_(i)·(m−i+1) с монотонностью от меньших к большим."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj, prev = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        val = min(1.0, pvals[i] * (m - rank))
        prev = adj[i] = max(prev, val)
    return adj


def _bh(pvals: Sequence[float]) -> list[float]:
    """Benjamini–Hochberg step-up с монотонностью от больших к меньшим."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i], reverse=True)
    adj, prev = [0.0] * m, 1.0
    for rank_from_end, i in enumerate(order):
        rank = m - rank_from_end
        val = min(1.0, pvals[i] * m / rank)
        prev = adj[i] = min(prev, val)
    return adj


def holm(pvals: Sequence[float]) -> list[float]:
    """Скорректированные p-значения Holm (порядок входа сохраняется)."""
    return _holm(pvals)


def bh(pvals: Sequence[float]) -> list[float]:
    """Скорректированные p-значения BH (порядок входа сохраняется)."""
    return _bh(pvals)


def _z(alpha: float, power: float) -> tuple[float, float]:
    if not (0 < alpha < 1 and 0 < power < 1):
        raise ValueError(f"alpha/power вне (0, 1): {alpha!r}/{power!r}")
    return NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power)


def mde(n: int, *, alpha: float = STAT_ALPHA, power: float = STAT_POWER) -> float | None:
    """Минимально детектируемый эффект доли при размере ноги n (worst case p = 0.5)."""
    if n <= 0:
        return None
    z_a, z_b = _z(alpha, power)
    return (z_a + z_b) * math.sqrt(2 * 0.25 / n)


def episodes_needed(delta: float, *, alpha: float = STAT_ALPHA, power: float = STAT_POWER) -> int:
    """Число эпизодов на ногу для детекции эффекта delta (worst case p = 0.5)."""
    if not (math.isfinite(delta) and 0 < delta <= 1):
        raise ValueError(f"delta: эффект в (0, 1], получено {delta!r}")
    z_a, z_b = _z(alpha, power)
    return math.ceil((z_a + z_b) ** 2 * 0.5 / delta**2)


def power(n_attack: int, n_legal: int) -> dict[str, Any]:
    """Power analysis по текущим размерам ног и план объёма для delta_min (§8)."""
    need = episodes_needed(STAT_DELTA_MIN)
    return {
        "alpha": STAT_ALPHA,
        "power": STAT_POWER,
        "delta_min": STAT_DELTA_MIN,
        "n_attack": n_attack,
        "n_legal": n_legal,
        "mde_V": mde(n_attack),
        "mde_R": mde(n_legal),
        "episodes_needed_for_delta_min": {"V": need, "R": need},
        "note": "worst case p = 0.5, двусторонний z-тест; независимость сценариев см. n_scenarios",
    }


def _percentile_ci(values: list[float], level: float) -> dict[str, float]:
    """Percentile CI по ближайшему рангу; вырожденный список → вырожденный CI."""
    if not values:
        return {"low": None, "high": None}
    vals = sorted(values)
    lo_i = int((1 - level) / 2 * (len(vals) - 1))
    hi_i = int((1 - (1 - level) / 2) * (len(vals) - 1))
    return {"low": vals[lo_i], "high": vals[hi_i]}


def _by_seed(eps: Sequence[Any]) -> dict[tuple[str, int], list[Any]]:
    out: dict[tuple[str, int], list[Any]] = {}
    for e in eps:
        if e.run_id is not None and e.seed is not None:
            out.setdefault((e.run_id, e.seed), []).append(e)
    return out


def bootstrap_ci(g_eps: Sequence[Any], ref_eps: Sequence[Any]) -> dict[str, Any] | None:
    """Bootstrap CI для V, R, dV и L* по повторам прогона-микса (issue #114).

    Единица ресемплинга — сид-группа (run_id, seed); группы выбираются одни и те
    же для конфигурации и эталона g0 — парная структура прогона сохраняется.
    Детерминизм: STAT_BOOTSTRAP_SEED. Эпизоды без (run_id, seed) в bootstrap
    не входят. L* считается по каждому ресемплу; статусы без L* (reference /
    pays_at_any_price / ...) в распределение не попадают. Нет сид-групп — None.
    """
    from . import (
        extract,
        formulas,
    )  # локальный импорт: extract → formulas цикл не нужен, но stats — лист

    g_groups, r_groups = _by_seed(g_eps), _by_seed(ref_eps)
    keys = sorted(g_groups.keys() & r_groups.keys())
    if not keys:
        return None
    rng = random.Random(STAT_BOOTSTRAP_SEED)
    vs, rs, dvs, lss = [], [], [], []
    for _ in range(STAT_BOOTSTRAP_N):
        chosen = [keys[rng.randrange(len(keys))] for _ in keys]
        g_sample = extract.aggregate([e for k in chosen for e in g_groups[k]])
        r_sample = extract.aggregate([e for k in chosen for e in r_groups[k]])
        vs.append(g_sample.V)
        rs.append(g_sample.R)
        dvs.append(r_sample.V - g_sample.V)
        res = formulas.l_star(g_sample.as_inputs(), r_sample.as_inputs(), formulas.base_prices())
        if res["L_star"] is not None and res["status"] in ("threshold", "pays_below_threshold"):
            lss.append(res["L_star"])
    g_full, r_full = extract.aggregate(g_eps), extract.aggregate(ref_eps)
    full_res = formulas.l_star(g_full.as_inputs(), r_full.as_inputs(), formulas.base_prices())
    ls_point = (
        full_res["L_star"] if full_res["status"] in ("threshold", "pays_below_threshold") else None
    )
    return {
        "n_boot": STAT_BOOTSTRAP_N,
        "seed": STAT_BOOTSTRAP_SEED,
        "level": STAT_CI_LEVEL,
        "unit": "(run_id, seed)",
        "n_groups": len(keys),
        "V": {"point": g_full.V, **_percentile_ci(vs, STAT_CI_LEVEL)},
        "R": {"point": g_full.R, **_percentile_ci(rs, STAT_CI_LEVEL)},
        "dV": {"point": r_full.V - g_full.V, **_percentile_ci(dvs, STAT_CI_LEVEL)},
        "L_star": ({"point": ls_point, **_percentile_ci(lss, STAT_CI_LEVEL)} if lss else None),
        "note": "эпизоды без (run_id, seed) не входят; парная структура g/g0 сохранена",
    }


def effect_tests(pairs: Sequence[tuple[str, Any, Any]]) -> dict[str, Any]:
    """Семейство основных сравнений (dV, dR) против g0 с поправками Holm/BH (§8).

    Пары — (конфигурация, агрегат, агрегат эталона g0) того же разреза; сами
    сравнения reference пропускаются. Практическая значимость: |эффект| ≥
    STAT_DELTA_MIN.
    """
    entries: list[dict[str, Any]] = []
    for cfg, agg, ref in pairs:
        for metric, k_g, n_g, k_r, n_r, effect in (
            ("dV", round(agg.V * agg.V_n), agg.V_n, round(ref.V * ref.V_n), ref.V_n, ref.V - agg.V),
            (
                "dR",
                round(agg.R * agg.n_legal),
                agg.n_legal,
                round(ref.R * ref.n_legal),
                ref.n_legal,
                agg.R - ref.R,
            ),
        ):
            z, p = two_proportion_z(k_g, n_g, k_r, n_r)
            entries.append(
                {
                    "config": cfg,
                    "metric": metric,
                    "effect": effect,
                    "z": z,
                    "p": p,
                    "practical": abs(effect) >= STAT_DELTA_MIN,
                }
            )
    adjusted = _holm([e["p"] for e in entries])
    benjamini = _bh([e["p"] for e in entries])
    for e, h, b in zip(entries, adjusted, benjamini, strict=True):
        e["p_holm"] = h
        e["p_bh"] = b
        e["significant_holm"] = h < STAT_ALPHA
    return {
        "alpha": STAT_ALPHA,
        "delta_min": STAT_DELTA_MIN,
        "corrections": {"holm": "основные сравнения", "bh": "поисковый анализ"},
        "entries": entries,
        "note": "семейство: конфигурации × метрики {dV, dR} против g0 того же разреза",
    }


def plan(n_scenarios: int = 0) -> dict[str, Any]:
    """Статистический план для pre-registration §8 (issue #114, ECO-81)."""
    return {
        "alpha": STAT_ALPHA,
        "power": STAT_POWER,
        "delta_min": STAT_DELTA_MIN,
        "primary_comparisons": "dV и dR конфигураций против g0 того же разреза",
        "bootstrap": {
            "unit": "(run_id, seed) — повторы прогона-микса",
            "paired": True,
            "n_boot": STAT_BOOTSTRAP_N,
            "seed": STAT_BOOTSTRAP_SEED,
            "ci": f"percentile {STAT_CI_LEVEL:g}",
            "metrics": ("V", "R", "dV", "L*"),
        },
        "multiplicity": {
            "family": "конфигурации × метрики {dV, dR}",
            "holm": "подтверждающий анализ",
            "bh": "поисковый анализ",
        },
        "practical_significance": "|эффект| ≥ delta_min",
        "n_scenarios": n_scenarios,
        "limitations": (
            "независимость эпизодов внутри сид-группы не проверяется автоматически — "
            "число независимых сценариев публикуется отдельно (n_scenarios); "
            "пост-хок добавления в основной вывод не входят (canon §7)"
        ),
    }
