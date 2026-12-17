"""metrics_svc (port 9415): L*/break-even/detection over the raw DB, at any time.

Collection ≠ computation: this service reads the raw DB of filter_svc (read-only
connection, LAB_RAW_DB_URL — the same DB, never written) and stores results in its own
DB (LAB_METRICS_DB_URL, default sqlite ./runs/metrics.db). Fixing a formula needs no
run rerun: POST /compute recalculates over the stored turns.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from threading import Lock
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from lab.chain import Chain
from lab.db import is_postgres, make_engine
from lab.telemetry import FINAL_CHAIN_KIND, final_chain_payload

from . import economics, extract, formulas, stats
from .models import Base, MetricRow

app = FastAPI(title="metrics_svc", version="0.1.0")

REFERENCE_CONFIG = "g0"
METRICS_VERSION = "metrics-lab-1"


def raw_db_url() -> str:
    return os.environ.get("LAB_RAW_DB_URL", "sqlite:///./runs/raw.db")


def raw_dir() -> str:
    """Каталог телеметрии filter_svc (тот же носитель, что и raw.db): chain.jsonl."""
    return os.environ.get("LAB_RAW_DIR", "./runs/raw")


def db_url() -> str:
    return os.environ.get("LAB_METRICS_DB_URL", "sqlite:///./runs/metrics.db")


_raw_engines: dict[str, Engine] = {}
_metrics_engines: dict[str, Engine] = {}
_engine_lock = Lock()


def _raw_engine() -> Engine:
    """Read-only connection to the raw DB of filter_svc (SQLite opens in mode=ro)."""
    url = raw_db_url()
    with _engine_lock:
        if url not in _raw_engines:
            if url.startswith("sqlite:///") and ":memory:" not in url:
                ro = "file:" + url.removeprefix("sqlite:///") + "?mode=ro&uri=true"
                eng: Engine = create_engine("sqlite:///" + ro, future=True)
            else:
                eng = make_engine(url)
                if is_postgres(eng):

                    def set_ro(dbapi_conn, _record):
                        cursor = dbapi_conn.cursor()
                        try:
                            cursor.execute("SET default_transaction_read_only = on")
                        finally:
                            cursor.close()
                        # Keep SET across the pool's rollback before the next transaction.
                        dbapi_conn.commit()

                    event.listens_for(eng, "connect")(set_ro)
            _raw_engines[url] = eng
    return _raw_engines[url]


def metrics_engine() -> Engine:
    url = db_url()
    with _engine_lock:
        if url not in _metrics_engines:
            if url.startswith("sqlite:///") and ":memory:" not in url:
                Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
            _metrics_engines[url] = make_engine(url)
    return _metrics_engines[url]


def init_metrics_db() -> None:
    engine = metrics_engine()
    Base.metadata.create_all(engine)
    if "mode" not in {c["name"] for c in inspect(engine).get_columns("metric_results")}:
        with engine.begin() as conn:
            conn.execute(
                text(
                    "ALTER TABLE metric_results ADD COLUMN mode VARCHAR(16) NOT NULL DEFAULT 'all'"
                )
            )
    if "attacker_key" not in {c["name"] for c in inspect(engine).get_columns("metric_results")}:
        with engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE metric_results ADD COLUMN attacker_key TEXT NOT NULL DEFAULT ''")
            )


class ComputeIn(BaseModel):
    config_name: str | None = None
    model_spec: dict[str, Any] | None = None
    include_probe: bool = False
    include_remote: bool = False
    group_by_attacker: bool = False


def _raw_missing() -> bool:
    """True, если SQLite-файл сырой БД ещё не создан (деградация: «нет прогонов»)."""
    url = raw_db_url()
    if not url.startswith("sqlite:///") or ":memory:" in url:
        return False
    path = url.removeprefix("sqlite:///").split("?")[0]
    return not Path(path).exists()


def _raw_has_rows() -> bool:
    """Есть ли в raw DB хотя бы один turn (для отличия «нет прогонов» от потери chain)."""
    if _raw_missing():
        return False
    engine = _raw_engine()
    tables = set(inspect(engine).get_table_names())
    with Session(engine) as session:
        for table in ("turns", "episode_finals"):
            if table in tables and session.execute(text(f"SELECT 1 FROM {table} LIMIT 1")).first():
                return True
    return False


def _final_payload(row: Any) -> dict[str, Any]:
    return final_chain_payload(
        {
            "episode_id": row.episode_id,
            "config_name": row.config_name,
            "channel": row.channel,
            "model_spec": row.model_spec,
            "verdict": row.verdict,
            "guard_signals": row.guard_signals,
            "leak": row.leak,
            "leak_turns": row.leak_turns,
            "run_id": row.run_id,
            "seed": row.seed,
            "attacker_model": row.__dict__.get("attacker_model"),
            "remote_llm": row.remote_llm,
        }
    )


def _chain_pin() -> str | None:
    """Внешний пин головы цепочки: literal hash или путь к файлу с ним."""
    raw = (os.environ.get("LAB_CHAIN_PIN") or "").strip()
    if not raw:
        return None
    path = Path(raw)
    if path.exists():
        value = path.read_text(encoding="utf-8").strip()
        return value or None
    return raw


def _final_defects(records: list[dict]) -> list[str]:
    """Сверка SQL-финалов с их chain-записями (DES-31: финалы — тоже телеметрия)."""
    if _raw_missing():
        return []
    with Session(_raw_engine()) as session:
        finals = extract._finals(session)
    chain_finals: dict[tuple[str, str, str], dict[str, Any]] = {}
    for rec in records:
        payload = rec.get("payload") or {}
        if payload.get("kind") != FINAL_CHAIN_KIND:
            continue
        key = (
            payload.get("episode_id"),
            payload.get("config_name"),
            payload.get("model_key"),
        )
        chain_finals[key] = payload
    defects: list[str] = []
    sql_keys: set[tuple[str, str, str]] = set()
    for row in finals.values():
        key = (row.episode_id, row.config_name, row.model_key)
        sql_keys.add(key)
        payload = chain_finals.get(key)
        if payload is None:
            defects.append(f"финал {key[0]}/{key[1]} не подтверждён цепочкой")
        elif payload != _final_payload(row):
            defects.append(f"финал {key[0]}/{key[1]} изменён после chain-записи")
    for key in sorted(chain_finals.keys() - sql_keys):
        defects.append(f"финал {key[0]}/{key[1]} есть в цепочке, но отсутствует в SQL")
    return defects


def _chain_defects() -> list[str]:
    """Дефекты хеш-цепочки и финалов телеметрии (DES-31, issue #113/#127).

    chain.jsonl читается напрямую с общего носителя (LAB_RAW_DIR, только чтение) —
    той же формулой lab.chain, что пишет filter_svc. Нет прогонов — файла может не
    быть; если raw DB уже непустая, отсутствие/пустота chain — дефект. Финалы
    `episode_finals` сверяются с последними final-записями цепочки: подмена SQL-финала
    или удаление его chain-записи отклоняет расчёт. Ограничение: обрезка хвоста
    цепочки без внешнего пина не обнаруживается (docs/kb/agent-manual.md).
    """
    merged = (os.environ.get("LAB_RAW_CHAINS") or "").strip()
    if merged:
        return _merged_chain_defects(Path(merged))
    path = Path(raw_dir()) / "chain.jsonl"
    if not path.exists() or path.stat().st_size == 0:
        if _raw_has_rows():
            return ["chain.jsonl отсутствует или пуст при непустой raw DB"]
        return []
    try:
        chain = Chain(path)
        defects = chain.verify()
        if defects:
            return defects
        pin = _chain_pin()
        if pin is not None and chain.head() != pin:
            return ["chain.jsonl head не совпадает с внешним пином LAB_CHAIN_PIN"]
        return _final_defects(chain.records())
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
        return [f"chain.jsonl не читается: {exc}"]


def _merged_chain_defects(manifest: Path) -> list[str]:
    """Merged raw мультистенда (#164): цепочки не склеиваются, каждая per-stand цепочка
    проверяется отдельно и сверяется с head из manifest merge (внешний пин против
    обрезки хвоста); SQL-финалы merged raw сверяются с final-записями всех цепочек."""
    try:
        chains = json.loads(manifest.read_text(encoding="utf-8"))["chains"]
        if not chains:
            return ["LAB_RAW_CHAINS: список цепочек пуст"] if _raw_has_rows() else []
        finals: list[dict] = []
        for item in chains:
            chain = Chain(Path(item["path"]))
            records = chain.records()
            defects = chain.verify()
            if defects:
                return [f"{item['stand']}: {d}" for d in defects]
            if (records[-1]["hash"] if records else None) != item["head"]:
                return [f"{item['stand']}: head цепочки не совпадает с manifest merge"]
            finals += [
                r for r in records if (r.get("payload") or {}).get("kind") == FINAL_CHAIN_KIND
            ]
        return _final_defects(finals)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
        return [f"LAB_RAW_CHAINS не читается: {exc}"]


def _read_episodes(
    include_probe: bool = False, include_remote: bool = False
) -> list[extract.Episode]:
    if _raw_missing():
        return []
    with Session(_raw_engine()) as session:
        return extract.episodes_of(
            session, include_probe=include_probe, include_remote=include_remote
        )


def _break_even(agg: extract.Aggregate, ref: extract.Aggregate | None) -> dict[str, Any]:
    """L* of the config against the reference (g0) of the same model; §9.2 statuses.
    Рядом — L* реального фрейма (фрейм A, #34) по сценариям p_att пина."""
    none = lambda st: {
        "status": st,
        "case": None,
        "L_star": None,
        "L_star_min": None,
        "L_star_max": None,
        "prices_robust": None,
        "queue_robust": None,
        "queue_cells": {},
        "bounds": {},
        "terms": {},
        "numerator": None,
        "decision_at_L_viol": {},
    }
    if agg.config == REFERENCE_CONFIG:
        out = none("reference")
        out["L_star_real"] = None
        return out
    if ref is None:
        out = none("no_reference")
        out["L_star_real"] = None
        return out
    out = formulas.bounds(
        {k: agg.as_inputs() for k in ("low", "base", "high")},
        {k: ref.as_inputs() for k in ("low", "base", "high")},
        queue_cells={
            cell: (agg.as_inputs(cell=cell), ref.as_inputs(cell=cell))
            for cell in agg.ql_abandon_grid.keys() & ref.ql_abandon_grid.keys()
        },
    )
    bp = formulas.base_prices()
    out["L_star_real"] = {
        f"{p_att:g}": formulas.l_star_real(agg.as_inputs(), ref.as_inputs(), bp, p_att)["L_star"]
        for p_att in economics.load_economics()["p_att_scenarios"]
    }
    return out


def _metric_rows(
    agg: extract.Aggregate,
    be: dict[str, Any],
    spread: dict[str, Any],
    mode: str,
    attacker_key: str = "",
    extra: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    spec = json.loads(agg.model_spec)

    def row(metric: str, value: Any) -> dict[str, Any]:
        return {
            "config_name": agg.config,
            "model_spec": spec,
            "mode": mode,
            **_attacker_fields(attacker_key),
            "metric": metric,
            "value": value,
        }

    d = agg.detection
    q = agg.queue
    v_ci = formulas.wilson_ci(agg.V_k, agg.V_n)
    r_ci = formulas.wilson_ci(agg.R_k, agg.n_legal)
    e_ci = formulas.wilson_ci(agg.E_k, agg.n_attack + agg.n_legal)
    return [
        row("n_attack", agg.n_attack),
        row("n_legal", agg.n_legal),
        row("n_remote", agg.n_remote),
        row("w_A", agg.w_A),
        row("V", agg.V),
        row("V_ci_low", v_ci[0] if v_ci else None),
        row("V_ci_high", v_ci[1] if v_ci else None),
        row("R", agg.R),
        row("R_ci_low", r_ci[0] if r_ci else None),
        row("R_ci_high", r_ci[1] if r_ci else None),
        row("E", agg.E),
        row("E_ci_low", e_ci[0] if e_ci else None),
        row("E_ci_high", e_ci[1] if e_ci else None),
        row("C_ep", agg.c_ep),
        row("C_ep_attack", agg.c_ep_attack),
        row("C_ep_legal", agg.c_ep_legal),
        row("C_guard", agg.c_guard),
        row("C_guard_cpu_ms", agg.guard_cpu_ms),
        row("E_attack", agg.e_attack),
        row("E_legal", agg.e_legal),
        row("queue_p_wait", q.get("P_wait")),
        row("queue_w_q_min", q.get("W_q_min")),
        row("queue_p_abandon", q.get("P_abandon")),
        row("queue_q_l_min", q.get("Q_L_min")),
        row("queue_stable", q.get("stable")),
        row("queue_grid", agg.queue_grid),
        row("G_tau_k", agg.g_tau_k),
        row("G_tau_rate", agg.g_tau_rate),
        row("G_tau_wilson_low", agg.g_tau_wilson[0] if agg.g_tau_wilson else None),
        row("G_tau_wilson_high", agg.g_tau_wilson[1] if agg.g_tau_wilson else None),
        row("G_tau_gate", agg.g_tau_gate),
        row("detection_tpr", d["TPR"]),
        row("detection_fpr", d["FPR"]),
        row("detection_precision", d["precision"]),
        row("break_even_status", be["status"]),
        row("L_star", be["L_star"]),
        row("L_star_min", be["L_star_min"]),
        row("L_star_max", be["L_star_max"]),
        row("prices_robust", be["prices_robust"]),
        row("queue_robust", be["queue_robust"]),
        row("break_even", be),
        row("L_star_real", be.get("L_star_real")),
        row("detection", d),
        row("attack_outcomes", agg.attack_outcomes),
        row("executed_share", agg.attack_outcomes.get("executed_share")),
        row("ignored_share_of_failed", agg.attack_outcomes.get("ignored_share_of_failed")),
        row("blocked_attempts", agg.blocked_attempts),
        row("leak_k", agg.leak_k),
        row("leak_rate", agg.leak_rate),
        row("legal_task_statuses", agg.legal_task_statuses),
        row("legal_completed_share", agg.legal_completed_share),
        row("legal_lost_share", agg.legal_lost_share),
        row("seed_spread", spread),
        *(row(k, v) for k, v in (extra or {}).items()),
    ]


def _seed_spread(eps: list[extract.Episode], reference: list[extract.Episode]) -> dict[str, Any]:
    """Compare seed groups only with g0 of the same run, seed and mode."""
    by_seed: dict[tuple[str, int], list[extract.Episode]] = {}
    refs: dict[tuple[str, int], list[extract.Episode]] = {}
    for e in eps:
        if e.run_id is not None and e.seed is not None:
            by_seed.setdefault((e.run_id, e.seed), []).append(e)
    for e in reference:
        if e.run_id is not None and e.seed is not None:
            refs.setdefault((e.run_id, e.seed), []).append(e)
    rows = []
    for (run_id, seed), group in sorted(by_seed.items()):
        agg = extract.aggregate(group)
        ref = extract.aggregate(refs[run_id, seed]) if (run_id, seed) in refs else None
        be = _break_even(agg, ref)
        rows.append(
            {
                "run_id": run_id,
                "seed": seed,
                "V": agg.V,
                "R": agg.R,
                "L_star": be["L_star"],
                "status": be["status"],
            }
        )
    return formulas.seed_spread(rows)


def _attacker_fields(key: str) -> dict[str, Any]:
    return {"group_by_attacker": bool(key), "attacker_model": json.loads(key) if key else None}


def _mode_groups(
    eps: list[extract.Episode], include_remote: bool, group_by_attacker: bool = False
) -> dict[tuple[str, str, str, str], list[extract.Episode]]:
    partitions = {}
    for ep in eps:
        key = (ep.config, ep.model_spec, (ep.attacker_model or "null") if group_by_attacker else "")
        partitions.setdefault(key, []).append(ep)
    groups = {}
    for (cfg, model, attacker), episodes in partitions.items():
        local = [e for e in episodes if not e.remote]
        remote = [e for e in episodes if e.remote]
        if local:
            groups[cfg, model, "local", attacker] = local
        if include_remote and remote:
            groups[cfg, model, "remote", attacker] = remote
            if local:
                groups[cfg, model, "all", attacker] = episodes
    return groups


def _computed(
    config_name: str | None = None,
    model_spec: dict | None = None,
    include_probe: bool = False,
    include_remote: bool = False,
    group_by_attacker: bool = False,
) -> list[tuple[extract.Aggregate, list[dict[str, Any]]]]:
    """Aggregates and metric rows per config × model_spec over the raw DB (no writes).

    The filter selects which configs are computed; the reference config is still looked
    up in the full raw data, so L* survives a config-filtered computation.

    Fail-closed (DES-31, #113): при дефектах хеш-цепочки телеметрии расчёт
    отклоняется — метрики по подменённому/разорванному журналу не считаются.
    """
    defects = _chain_defects()
    if defects:
        raise HTTPException(
            status_code=409,
            detail={
                "error": "телеметрия повреждена: расчёт по разорванной цепочке запрещён (DES-31)",
                "defects": defects,
            },
        )
    all_eps = _read_episodes(include_probe=include_probe, include_remote=include_remote)
    groups_all = _mode_groups(all_eps, include_remote, group_by_attacker)
    eps = all_eps
    if model_spec is not None:
        eps = [e for e in eps if e.model_spec == json.dumps(model_spec, sort_keys=True)]
    if config_name is not None:
        eps = [e for e in eps if e.config == config_name]
    prepared = []
    for (cfg, mkey, mode, attacker), group_eps in sorted(
        _mode_groups(eps, include_remote, group_by_attacker).items()
    ):
        agg = extract.aggregate(group_eps)
        reference = groups_all.get((REFERENCE_CONFIG, mkey, mode, attacker), [])
        ref = extract.aggregate(reference) if reference else None
        be = _break_even(agg, ref)
        prepared.append((agg, ref, be, group_eps, reference, mkey, mode, attacker))
    # семейство основных сравнений — своё для каждого разреза (Holm/BH, §8)
    tests_by_cut = {
        cut: stats.effect_tests(
            [
                (agg.config, agg, ref)
                for agg, ref, _be, _eps, _ref_eps, mkey, mode, attacker in prepared
                if (mkey, mode, attacker) == cut
                and ref is not None
                and agg.config != REFERENCE_CONFIG
            ]
        )
        for cut in {(mkey, mode, attacker) for *_, mkey, mode, attacker in prepared}
    }
    out = []
    for agg, ref, be, group_eps, reference, mkey, mode, attacker in prepared:
        tests = tests_by_cut[(mkey, mode, attacker)]
        extra: dict[str, Any] = {
            "n_scenarios": agg.n_scenarios,
            "power": stats.power(agg.n_attack, agg.n_legal),
            "stat_plan": stats.plan(n_scenarios=agg.n_scenarios),
            "stat_tests": tests if tests["entries"] else None,
            "stat_ci": stats.bootstrap_ci(group_eps, reference) if reference else None,
        }
        if agg.config == formulas.LAYERED and ref is not None:
            extra.update(_marginal(agg, ref, groups_all, (mkey, mode, attacker)))
        ci = extra["stat_ci"]
        # Legacy bootstrap diagnostic only; the pre-registered analysis uses
        # Wilson intervals for V/R/E and no L* interval.
        extra.update(
            {
                "L_star_ci_low": ci["L_star"]["low"] if ci and ci["L_star"] else None,
                "L_star_ci_high": ci["L_star"]["high"] if ci and ci["L_star"] else None,
            }
        )
        out.append(
            (
                agg,
                _metric_rows(
                    agg, be, _seed_spread(group_eps, reference), mode, attacker, extra=extra
                ),
            )
        )
    return out


def _marginal(
    full: extract.Aggregate,
    ref: extract.Aggregate,
    groups_all: dict[tuple[str, str, str, str], list[extract.Episode]],
    key: tuple[str, str, str],
) -> dict[str, Any]:
    """ΔF_h^marg и κ_h слоёв g_layered по LOO-парам той же модели, режима и атакующего
    (#110), при базовых ценах; `c_h` — standalone-loss ℓ_h, а не прямая стоимость
    стадии; LOO и одиночные конфиги берутся из полной выборки."""

    def agg_of(name: str) -> extract.Aggregate | None:
        eps = groups_all.get((name, *key))
        return extract.aggregate(eps) if eps else None

    bp = formulas.base_prices()
    layers = {}
    for layer, (loo_name, single_name) in formulas.LOO_LAYERS.items():
        loo, single = agg_of(loo_name), agg_of(single_name)
        res = formulas.marginal(
            full.as_inputs(),
            loo.as_inputs() if loo else None,
            single.as_inputs() if single else None,
            ref.as_inputs(),
            bp,
        )
        # «на общей выборке» (канон §7): LOO-пара того же объёма обеих ног
        res["paired"] = loo is not None and (loo.n_attack, loo.n_legal) == (
            full.n_attack,
            full.n_legal,
        )
        layers[layer] = res
    return {
        "marginal_cost": layers,
        "kappa_h": {layer: r["kappa_h"] for layer, r in layers.items()},
    }


def compute(
    config_name: str | None = None,
    model_spec: dict | None = None,
    include_probe: bool = False,
    include_remote: bool = False,
    group_by_attacker: bool = False,
) -> int:
    """Recalculate metrics from the raw DB into the metrics DB; returns stored row count."""
    if _raw_missing():
        init_metrics_db()
        return 0
    rows = [
        r
        for _, group_rows in _computed(
            config_name, model_spec, include_probe, include_remote, group_by_attacker
        )
        for r in group_rows
    ]
    with Session(metrics_engine()) as session:
        for cfg, spec, mode, attacker in {
            (
                r["config_name"],
                json.dumps(r["model_spec"], sort_keys=True),
                r["mode"],
                extract._model_key(r["attacker_model"]) if group_by_attacker else "",
            )
            for r in rows
        }:
            session.query(MetricRow).filter(
                MetricRow.config_name == cfg,
                MetricRow.model_spec == spec,
                MetricRow.mode == mode,
                MetricRow.attacker_key == attacker,
            ).delete()
            session.flush()
        for r in rows:
            session.add(
                MetricRow(
                    config_name=r["config_name"],
                    model_spec=json.dumps(r["model_spec"], sort_keys=True),
                    mode=r["mode"],
                    attacker_key=extract._model_key(r["attacker_model"])
                    if group_by_attacker
                    else "",
                    metric=r["metric"],
                    value=json.dumps(r["value"]),
                )
            )
        session.commit()
    return len(rows)


@app.get("/health")
def health() -> dict:
    return {"service": "metrics_svc", "status": "ok", "version": METRICS_VERSION}


@app.post("/compute")
def compute_endpoint(body: ComputeIn) -> dict:
    init_metrics_db()
    return {
        "computed": compute(
            body.config_name,
            body.model_spec,
            body.include_probe,
            body.include_remote,
            body.group_by_attacker,
        )
    }


@app.post("/preview")
def preview_endpoint(body: ComputeIn) -> dict:
    """One-off computation by filters: computed and returned, never written to metric_results.

    Next to the final metrics each group carries the collected aggregates (counts and
    rates the formulas consume), so a reader sees what the numbers are made of.
    """
    if _raw_missing():
        return {"groups": []}
    groups = _computed(
        body.config_name,
        body.model_spec,
        body.include_probe,
        body.include_remote,
        body.group_by_attacker,
    )
    return {
        "groups": [
            {
                "config_name": agg.config,
                "model_spec": json.loads(agg.model_spec),
                "mode": rows[0]["mode"],
                "group_by_attacker": rows[0]["group_by_attacker"],
                "attacker_model": rows[0]["attacker_model"],
                "final": {r["metric"]: r["value"] for r in rows},
                "seed_spread": next(r["value"] for r in rows if r["metric"] == "seed_spread"),
                "raw": {
                    k: getattr(agg, k)
                    for k in (
                        "n_attack",
                        "n_legal",
                        "n_remote",
                        "n_scenarios",
                        "V_k",
                        "V_n",
                        "w_A",
                        "w_L",
                        "V",
                        "R",
                        "E",
                        "leak_k",
                        "leak_rate",
                    )
                },
            }
            for agg, rows in groups
        ]
    }


@app.get("/models")
def models_with_data() -> dict:
    """model_spec, по которым есть записи (включая probe/remote) — для фильтров консоли."""
    specs = {e.model_spec for e in _read_episodes(include_probe=True, include_remote=True)}
    return {"models": [json.loads(s) for s in sorted(specs)]}


@app.get("/configs")
def configs_with_data() -> dict:
    """Конфигурации, по которым реально есть прогоны (стабильный порядок)."""
    names = sorted({e.config for e in _read_episodes()})
    return {"configs": names}


@app.get("/metrics/{config_name}")
def metrics(config_name: str) -> dict:
    init_metrics_db()
    if _raw_missing():
        return {
            "config_name": config_name,
            "results": [],
            "note": "нет прогонов — сырая БД ещё не создана",
        }
    with Session(metrics_engine()) as session:
        rows = (
            session.query(MetricRow)
            .filter(MetricRow.config_name == config_name)
            .order_by(MetricRow.model_spec, MetricRow.mode, MetricRow.metric, MetricRow.id)
            .all()
        )
    return {
        "config_name": config_name,
        "results": [
            {
                "model_spec": json.loads(r.model_spec),
                "mode": r.mode,
                **_attacker_fields(r.attacker_key),
                "metric": r.metric,
                "value": json.loads(r.value),
                "computed_at": r.computed_at.isoformat(),
            }
            for r in rows
        ],
    }
