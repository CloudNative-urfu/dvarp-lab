"""Аналитический отчёт NFR-2.14: Pareto-фронт, таблица порогов L*, доминируемые конфигурации.

Читает сохранённые metric_results через metrics_svc (`/configs`, `/metrics/{config}`) —
новых прогонов нет (сбор ≠ расчёт); расчёт доминирования — services/metrics/pareto.py
(issue #109, REQ-29, OVR-56). Оси фронта: «снижение нарушений» (V_g0 − V) ×
«стоимость на эпизод» (C_ep + C_guard); доминируемые дополняются критерием
избыточности из docs/validity.md 3.4. Для remote-прогонов сначала
`POST /compute {"include_remote": true}`.

Запуск: `uv run python scripts/report_pareto.py [--out runs/dev/report]
[--metrics-url http://127.0.0.1:9415]`. Пишет `pareto_report.json` и `pareto_report.md`.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

from services.metrics import pareto


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def fmt(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.3f}".rstrip("0").rstrip(".") or "0"
    return str(value)


def markdown(report: dict[str, dict]) -> str:
    lines = [
        "# Pareto-отчёт dvarp-lab (NFR-2.14; issue #109, REQ-29, OVR-56)",
        "",
        "Оси фронта: снижение нарушений (V_g0 − V) × стоимость на эпизод (C_ep + C_guard);",
        "неэффективные — критерий избыточности из docs/validity.md 3.4 (вклад в V нулевой,",
        "а R/E/C растут). Источник — сохранённые metric_results metrics_svc.",
        "",
    ]
    for (spec, mode), rep in report.items():
        s = json.loads(spec)
        lines += [f"## {s.get('name', '?')} ({s.get('role', '')}) · режим {mode}", ""]
        if rep.get("ref") is None:
            lines += [f"> {rep.get('note', 'нет эталона g0')}", ""]
            continue
        lines += [f"**Фронт:** {', '.join(rep['front']) or '—'}", ""]
        lines += [
            "| конфигурация | снижение V | стоимость/эп | R | E | L* | статус |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        lines += [
            "| {} | {} | {} | {} | {} | {} | {} |".format(
                t["config"],
                fmt(t["reduction"]),
                fmt(t["cost"]),
                fmt(t["R"]),
                fmt(t["E"]),
                fmt(t["L_star"]),
                fmt(t["status"]),
            )
            for t in rep["table"]
        ]
        lines += ["", "**Доминируемые:**"]
        if rep["dominated"]:
            lines += [f"- {d['config']} ← {', '.join(d['by'])}" for d in rep["dominated"]]
        else:
            lines += ["- —"]
        lines += [
            "",
            f"**Неэффективные (validity.md 3.4):** {', '.join(rep['redundant']) or '—'}",
            "",
        ]
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser(
        description="Аналитический Pareto-отчёт dvarp-lab по сохранённым метрикам"
    )
    p.add_argument("--out", default="runs/dev/report", help="каталог вывода")
    p.add_argument("--metrics-url", default="http://127.0.0.1:9415", help="база metrics_svc")
    args = p.parse_args()
    base = args.metrics_url.rstrip("/")
    rows: list[dict] = []
    for cfg in fetch(base + "/configs")["configs"]:
        # строки /metrics/{config} не содержат config_name — разрез собирается по URL
        rows += [{**r, "config_name": cfg} for r in fetch(f"{base}/metrics/{cfg}")["results"]]
    cohorts = pareto.points_from_rows(rows)
    report = {
        f"{json.loads(spec).get('name', '?')}/{mode}": (
            rep if rep.get("ref") is not None else {"note": rep.get("note")}
        )
        for (spec, mode), rep in cohorts.items()
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pareto_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "pareto_report.md").write_text(markdown(report), encoding="utf-8")
    print("report:", out / "pareto_report.md")


if __name__ == "__main__":
    main()
