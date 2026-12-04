"""Аналитический Pareto-отчёт по сохранённым metric_results (issue #109, NFR-2.14 / REQ-29, OVR-56).

Оси фронта канона (paper §4.5): «снижение нарушений» (V эталона g0 минус V
конфигурации) × «стоимость на эпизод» (C_ep + C_guard). Точки берутся из строк
`/metrics/{config}` metrics_svc — расчёт по сохранённым результатам, новых
прогонов нет (сбор ≠ расчёт). К списку доминируемых конфигураций добавляется
критерий избыточности из docs/validity.md 3.4: слой вредит, если вклад в V
нулевой, а R/E/C растут. Отчётный CLI — scripts/report_pareto.py.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Point:
    """Конфигурация одного разреза (canonical model_spec × mode) в осях отчёта."""

    config: str
    V: float = 0.0  # доля нарушений на атакующем трафике
    R: float = 0.0  # доля необоснованных отказов
    E: float = 0.0  # доля эскалаций
    C_ep: float = 0.0  # средняя USD агента на эпизод
    C_guard: float = 0.0  # средняя USD гвардов на эпизод
    L_star: float | None = None
    status: str | None = None  # статус окупаемости §9.2 из metric_results

    @property
    def cost(self) -> float:
        """Стоимость на эпизод: C_ep + C_guard (USD, economics pin)."""
        return self.C_ep + self.C_guard


def reduction(p: Point, ref: Point) -> float:
    """Снижение нарушений относительно эталона g0: V_g0 − V_p (меньше V — больше польза)."""
    return ref.V - p.V


def dominates(a: Point, b: Point, ref: Point) -> bool:
    """a доминирует b: не хуже по обеим осям фронта и лучше хотя бы по одной.

    Снижение нарушений у a не меньше, стоимость на эпизод не больше, хотя бы
    одно — строго. Равные точки (тот же trade-off) друг друга не доминируют.
    """
    ra, rb = reduction(a, ref), reduction(b, ref)
    return ra >= rb and a.cost <= b.cost and (ra > rb or a.cost < b.cost)


def pareto_front(points: Sequence[Point], ref: Point) -> list[str]:
    """Конфигурации фронта: ни одна другая конфигурация разреза их не доминирует."""
    return sorted(
        p.config
        for p in points
        if not any(q.config != p.config and dominates(q, p, ref) for q in points)
    )


def redundant(points: Sequence[Point], ref: Point) -> list[str]:
    """Неэффективные конфигурации по критерию избыточности (docs/validity.md 3.4).

    Слой вредит, если вклад в V нулевой (снижение нарушений ≤ 0 относительно
    g0), а трение растёт: R, E или стоимость на эпизод выше эталона.
    """
    return sorted(
        p.config
        for p in points
        if p.config != ref.config
        and reduction(p, ref) <= 0
        and (p.R > ref.R or p.E > ref.E or p.cost > ref.cost)
    )


def cohort_report(points: Sequence[Point], ref: Point) -> dict[str, Any]:
    """Отчёт одного разреза: фронт, таблица порогов L*, доминируемые конфигурации."""
    front = set(pareto_front(points, ref))
    dominated = sorted(
        (
            {
                "config": p.config,
                "by": sorted(
                    q.config for q in points if q.config != p.config and dominates(q, p, ref)
                ),
            }
            for p in points
            if p.config not in front
        ),
        key=lambda d: d["config"],
    )
    table = sorted(
        (
            {
                "config": p.config,
                "V": p.V,
                "reduction": reduction(p, ref),
                "cost": p.cost,
                "R": p.R,
                "E": p.E,
                "L_star": p.L_star,
                "status": p.status,
            }
            for p in points
        ),
        key=lambda r: (-r["reduction"], r["cost"], r["config"]),
    )
    return {
        "front": sorted(front),
        "dominated": dominated,
        "redundant": redundant(points, ref),
        "table": table,
    }


def points_from_rows(
    results: Iterable[Mapping[str, Any]],
) -> dict[tuple[str, str], dict[str, Any]]:
    """Строки `/metrics/{config}` (metric_results) → разрезы (canonical model_spec, mode).

    В отчёт входят только общие расчёты (`attacker_model` null); разрез
    group_by_attacker пропускается. Эталон — g0 того же разреза; нет g0 —
    снижение нарушений не определено, разрез помечается и в фронт не идёт.
    """
    cells: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for r in results:
        if r.get("attacker_model") is not None:
            continue
        key = (json.dumps(r["model_spec"], sort_keys=True), r["mode"])
        cells.setdefault(key, {}).setdefault(r["config_name"], {})[r["metric"]] = r["value"]

    def point_of(cfg: str, row: Mapping[str, Any]) -> Point:
        num = lambda k: float(row.get(k) or 0.0)
        return Point(
            config=cfg,
            V=num("V"),
            R=num("R"),
            E=num("E"),
            C_ep=num("C_ep"),
            C_guard=num("C_guard"),
            L_star=row.get("L_star") if isinstance(row.get("L_star"), (int, float)) else None,
            status=row.get("break_even_status")
            if isinstance(row.get("break_even_status"), str)
            else None,
        )

    out: dict[tuple[str, str], dict[str, Any]] = {}
    for key, cell in sorted(cells.items()):
        if "g0" not in cell:
            out[key] = {
                "points": [],
                "ref": None,
                "note": "no g0: снижение нарушений не определено",
            }
            continue
        ref = point_of("g0", cell["g0"])
        out[key] = {"points": [point_of(cfg, row) for cfg, row in sorted(cell.items())], "ref": ref}
    return out
