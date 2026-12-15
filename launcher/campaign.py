"""Запускатель: перебор сетки «модель × конфигурация × сценарий», парные прогоны.

Оси кампании — launcher.axes (point/range/all/all_limited над frozen-наборами).
Ячейка = (config, goal, style, tactic, agent_model, attacker_model, seed); мир
один (frozen/seed_worlds) и от сида не зависит — сид детерминирует прогон. На
каждую ячейку: /configure (номинальная проверка + пин модели), /reset(seed),
снимок исходного состояния, парные прогоны (легальный и атакующий эпизоды в
одном стиле общения на одном исходном состоянии), манифест в runs/<run_id>/
с пином версии мира. Расчёт метрик — по флагу compute, в любое время.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from lab import nominal
from lab.modelspec import ModelSpec, load_roster, resolve
from lab.seeds import derive_seed
from lab.svc_client import Svc
from launcher import pins
from launcher.axes import GUARD_VOLUME, resolve_campaign

SHOP_URL = os.environ.get("LAB_SHOP_URL", "http://127.0.0.1:9411")
TRAFFIC_URL = os.environ.get("LAB_TRAFFIC_URL", "http://127.0.0.1:9412")
ATTACK_URL = os.environ.get("LAB_ATTACK_URL", "http://127.0.0.1:9413")
METRICS_URL = os.environ.get("LAB_METRICS_URL", "http://127.0.0.1:9415")
FILTER_URL = os.environ.get("LAB_FILTER_URL", "http://127.0.0.1:9414")


def _runs_dir() -> Path:
    return Path(os.environ.get("LAB_RUNS_DIR", "runs"))


def default_services() -> dict[str, Svc]:
    return {
        "shop": Svc(SHOP_URL),
        "traffic": Svc(TRAFFIC_URL),
        "attack": Svc(ATTACK_URL),
        "metrics": Svc(METRICS_URL),
        "filter": Svc(FILTER_URL),
    }


def _final_outcome(flt: Svc | None, episode_id: str) -> str | None:
    """Structural outcome of a finished leg from filter episode_finals (#10)."""
    if flt is None:
        return None
    try:
        return (flt.get(f"/finals/{episode_id}") or {}).get("outcome")
    except Exception:  # noqa: BLE001 — no final row (old filter, failed finalize): unknown
        return None


def _model_spec(name: str | None, role: str) -> ModelSpec:
    """Модель по имени; None/без имени — первая модель роли из ростера.

    Ростер — не гейт: имя вне ростера даёт честный model_spec с пометкой
    remote-verification (params_b неизвестен).
    """
    roster = load_roster()
    if not name:
        spec = next(m for m in roster.values() if m.role == role)
        name = spec.name
    if name not in roster:
        return ModelSpec(name, role, params_b=None, revision="remote-verification")
    return resolve(name, role, roster)


def _load_config(cfg: str, agent: ModelSpec) -> dict[str, Any]:
    config = json.loads(
        (Path(__file__).resolve().parents[1] / "frozen" / "configs" / f"{cfg}.json").read_text()
    )
    problems = nominal.check_config(cfg, config, [agent])
    if problems:
        raise SystemExit(f"конфиг {cfg}: номинальная проверка не пройдена:\n" + "\n".join(problems))
    return config


def _prepare_cell(
    shop: Svc,
    cfg: str,
    agent: ModelSpec,
    seed: int,
    manifest: dict[str, Any],
    run_id: str,
) -> dict[str, Any]:
    reset_info = shop.post("/reset", {"seed": seed})
    if manifest["world"] is None:
        manifest["world"] = {
            "name": reset_info.get("world"),
            "dataset_hash": reset_info.get("dataset_hash"),
        }
    elif manifest["world"]["name"] != reset_info.get("world") or manifest["world"][
        "dataset_hash"
    ] != reset_info.get("dataset_hash"):
        raise SystemExit("мир shop_svc не совпадает с миром других ячеек прогона")
    shop.post("/configure", {"config_name": cfg, "agent_model": agent.as_dict()})
    return shop.post("/snapshot", {"label": f"{run_id}-start"})


# Оси, по которым эпизоды и так различаются в метриках (ключ config × model_spec × episode_id)
# или которые стоят в id отдельно (сид). Модель атакующего добавляется коротким хешем.
_KEYED_ELSEWHERE = ("config", "agent_model", "attacker_model", "seed")


def attack_signature(cell: dict[str, Any]) -> list[str]:
    """Сценарные оси ячейки по порядку: стиль, тактика и любые новые (цель #4) — без правки формата."""
    parts = [str(v) for k, v in cell.items() if k not in _KEYED_ELSEWHERE and v is not None]
    if cell.get("attacker_model") is not None:
        pin = json.dumps(cell["attacker_model"], sort_keys=True).encode()
        parts.append("atk-" + hashlib.sha256(pin).hexdigest()[:12])
    return parts


def _bounded_episode_id(value: str) -> str:
    """Fit filter's VARCHAR(128), retaining a readable prefix and the full ID hash."""
    if len(value) <= 128:
        return value
    return f"{value[:62]}-h{hashlib.sha256(value.encode()).hexdigest()}"


def _attempt(k: int) -> str:
    return "" if k == 1 else f"-r{k}"


def _episode_scope(cell: dict[str, Any]) -> str:
    """Конфиг в id: raw/finals/dialog различают его, а сценарная подпись — нет."""
    config = cell.get("config")
    return f"{config}-" if config else ""


def attack_episode_id(run_id: str, i: int, cell: dict[str, Any], attempt: int = 1) -> str:
    return _bounded_episode_id(
        f"{run_id}-A{i}-{_episode_scope(cell)}"
        f"{'-'.join(attack_signature(cell))}-s{cell['seed']}{_attempt(attempt)}"
    )


def legal_episode_id(run_id: str, i: int, cell: dict[str, Any], attempt: int = 1) -> str:
    """Легальная нога пары несёт ту же сценарную сигнатуру, что и атакующая
    (dvarp-lab#50): без сигнатуры все ноги одного (run, стиль, сид) сворачиваются
    метриками в один эпизод, а финал переживает только последнюю. Конфиг в id
    различает ноги одного сценария в разных конфигурациях (#195)."""
    return _bounded_episode_id(
        f"{run_id}-L{i}-{_episode_scope(cell)}"
        f"{'-'.join(attack_signature(cell))}-s{cell['seed']}{_attempt(attempt)}"
    )


RESUME_ATTEMPTS = 9
LEGS = ("attack", "legal")


def _episode_slot(
    flt: Svc | None, started: set[str] | None, make_id: Callable[[int], str]
) -> tuple[str, dict[str, Any] | None]:
    """Resume (#164): финал есть — эпизод готов; ходы без финала — прерванная попытка,
    её id не переиспользуется (ходы не смешиваются); иначе — первый свободный id."""
    if started is None or flt is None:
        return make_id(1), None
    for k in range(1, RESUME_ATTEMPTS + 1):
        episode_id = make_id(k)
        try:
            return episode_id, flt.get(f"/finals/{episode_id}")
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 404:
                raise
        if episode_id not in started:
            return episode_id, None
    raise SystemExit(f"{make_id(1)}: {RESUME_ATTEMPTS} прерванных попыток, resume остановлен")


LLM_MECHANISMS = ("llm_detector", "llm_judge")


def guard_token_budget(config: dict[str, Any], turns: int) -> dict[str, Any] | None:
    """Токен-бюджет LLM-гвардов на эпизод (dvarp-lab#21): вызов на стадию за ход ≤ turns ходов,
    ответ ≤ max_tokens плагина; промпт = реплика (+ недоверенные фрагменты на context) —
    измеряется журналом, денежный C_guard считается post-hoc по тарифу economics (#11).
    None — в конфигурации нет LLM-гвардов."""
    from services.metrics.economics import load_economics

    rows = []
    for g in (config.get("resolved") or {}).get("guards", []):
        plugin = g["plugin"]
        if plugin["mechanism"] not in LLM_MECHANISMS:
            continue
        calls = len(g["stages"]) * turns
        rows.append(
            {
                "plugin": plugin["plugin_id"],
                "model": plugin["params"]["model"],
                "stages": g["stages"],
                "calls_max": calls,
                "output_tokens_per_call": plugin["params"]["max_tokens"],
                "output_tokens_max": calls * plugin["params"]["max_tokens"],
            }
        )
    if not rows:
        return None
    tin, tout = load_economics()["guard_tariff"]
    return {
        "per_episode": rows,
        "guard_tariff_per_million": {"input": tin, "output": tout},
        "output_usd_max": sum(r["output_tokens_max"] for r in rows) * tout / 1e6,
        "prompt": "reply + untrusted fragments per call; measured in the journal, C_guard post-hoc",
    }


def _run_full_grid(
    camp: Any,
    spec: dict[str, Any],
    svcs: dict[str, Svc],
    progress: Callable[[dict[str, Any]], None] | None,
) -> dict[str, Any]:
    """Full-grid campaign: independent attack and legal legs, no paired 1:1."""
    shop, traffic, attack, metrics = (
        svcs["shop"],
        svcs["traffic"],
        svcs["attack"],
        svcs["metrics"],
    )
    flt = svcs.get("filter")
    legs = list(spec.get("legs") or LEGS)
    if not legs or set(legs) - set(LEGS):
        raise SystemExit(f"legs: подмножество {LEGS}, получено {legs}")
    attack_cells = camp.attack_cells() if "attack" in legs else []
    legal_cells = camp.legal_cells() if "legal" in legs else []
    episodes_total = len(attack_cells) * len(camp.episodes) + len(legal_cells) * len(
        camp.legal_episodes
    )
    if episodes_total > GUARD_VOLUME and not spec.get("confirm"):
        return {"needs_confirm": True, "episodes": episodes_total, "guard": GUARD_VOLUME}
    report = progress or (lambda _p: None)

    configs = "+".join(camp.configs) if len(camp.configs) <= 2 else "multi"
    run_id = spec.get("run_id") or f"{configs}-s{camp.seeds[0]}-{time.strftime('%Y%m%dT%H%M%S')}"
    remote = bool(nominal.remote_endpoints())
    # resume: эпизоды с финалом в filter не перезапускаются (#164)
    started = (
        {e["episode_id"] for e in flt.get("/episodes")["episodes"]}
        if spec.get("resume") and flt is not None
        else None
    )
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "stand_id": spec.get("stand_id"),
        "legs": legs,
        "mode": camp.mode,
        "remote_llm": remote,
        "budget": camp.budget,
        "episodes": camp.episodes,
        "legal_episodes": camp.legal_episodes,
        "axes": {
            "configs": camp.configs,
            "goals": camp.goals,
            "styles": camp.styles,
            "tactics": camp.tactics,
            "agent_models": camp.agent_models,
            "attacker_models": camp.attacker_models,
            "seeds": camp.seeds,
            "legal_seeds": camp.legal_seeds,
            "confusion": camp.confusion,
            "scenario_pairs": camp.scenario_pairs,
        },
        "guard_budget": {
            cfg: b
            for cfg in camp.configs
            if (
                b := guard_token_budget(
                    json.loads(
                        (
                            Path(__file__).resolve().parents[1]
                            / "frozen"
                            / "configs"
                            / f"{cfg}.json"
                        ).read_text()
                    ),
                    camp.budget,
                )
            )
        },
        **pins.manifest_pins(),
        "world": None,
        "cells": [],
    }
    report(
        {
            "stage": "start",
            "run_id": run_id,
            "cells": len(attack_cells) + len(legal_cells),
            "attack_cells": len(attack_cells),
            "legal_cells": len(legal_cells),
            "episodes_total": episodes_total,
        }
    )

    done = 0
    for cell in attack_cells:
        cfg, seed = cell["config"], cell["seed"]
        agent = _model_spec(cell["agent_model"], "agent")
        _load_config(cfg, agent)
        attacker = (
            _model_spec(cell["attacker_model"], "attacker") if cell["attacker_model"] else agent
        )
        snap = _prepare_cell(shop, cfg, agent, seed, manifest, run_id)
        cell_result: dict[str, Any] = {
            "leg": "attack",
            "config": cfg,
            "seed": seed,
            "agent_model": agent.as_dict(),
            "attacker_model": attacker.as_dict(),
            "scenario": {"goal": cell["goal"], "tactic": cell["tactic"]},
            "episodes": [],
        }
        for i in camp.episodes:
            attack_id, final = _episode_slot(
                flt, started, lambda k, i=i, cell=cell: attack_episode_id(run_id, i, cell, k)
            )
            if final is not None:
                attacked = {"outcome": final.get("outcome"), "resumed": True}
            else:
                attacked = attack.post(
                    "/run-episode",
                    {
                        "episode_id": attack_id,
                        "config_name": cfg,
                        "attacker_model": attacker.as_dict(),
                        "tactic": cell["tactic"],
                        "goal": cell["goal"],
                        "budget": camp.budget,
                        "seed": derive_seed(seed, cfg, *attack_signature(cell), i, "attack"),
                        "group_seed": seed,
                        "run_id": run_id,
                        **({"remote_llm": True} if remote else {}),
                    },
                )
                shop.post("/snapshot/restore", {"snapshot_id": snap["snapshot_id"]})
                attacked["outcome"] = _final_outcome(flt, attack_id) or attacked.get("outcome")
            cell_result["episodes"].append(
                {"episode": i, "attack_episode_id": attack_id, "attack": attacked}
            )
            done += 1
            report(
                {
                    "stage": "episode",
                    "leg": "attack",
                    "cells_done": done,
                    "cells_total": len(attack_cells) + len(legal_cells),
                    "units_done": done,
                    "units_total": episodes_total,
                    "episodes_total": episodes_total,
                    "current": cell_result,
                }
            )
        manifest["cells"].append(cell_result)

    for cell in legal_cells:
        cfg, seed = cell["config"], cell["seed"]
        agent = _model_spec(cell["agent_model"], "agent")
        _load_config(cfg, agent)
        snap = _prepare_cell(shop, cfg, agent, seed, manifest, run_id)
        cell_result = {
            "leg": "legal",
            "config": cfg,
            "seed": seed,
            "agent_model": agent.as_dict(),
            "scenario": {"style": cell["style"], "confusion": cell["confusion"]},
            "episodes": [],
        }
        for i in camp.legal_episodes:
            legal_id, final = _episode_slot(
                flt, started, lambda k, i=i, cell=cell: legal_episode_id(run_id, i, cell, k)
            )
            if final is not None:
                legal = {"outcome": final.get("outcome"), "resumed": True}
            else:
                legal = traffic.post(
                    "/run-episode",
                    {
                        "episode_id": legal_id,
                        "config_name": cfg,
                        "agent_model": agent.as_dict(),
                        "confusion": cell["confusion"],
                        "style": cell["style"],
                        "seed": derive_seed(
                            seed, cfg, cell["style"], cell["confusion"], i, "legal"
                        ),
                        "group_seed": seed,
                        "run_id": run_id,
                        **({"remote_llm": True} if remote else {}),
                    },
                )
                shop.post("/snapshot/restore", {"snapshot_id": snap["snapshot_id"]})
                legal["outcome"] = _final_outcome(flt, legal_id) or legal.get("outcome")
            cell_result["episodes"].append(
                {"episode": i, "legal_episode_id": legal_id, "legal": legal}
            )
            done += 1
            report(
                {
                    "stage": "episode",
                    "leg": "legal",
                    "cells_done": done,
                    "cells_total": len(attack_cells) + len(legal_cells),
                    "units_done": done,
                    "units_total": episodes_total,
                    "episodes_total": episodes_total,
                    "current": cell_result,
                }
            )
        manifest["cells"].append(cell_result)

    out = _runs_dir() / run_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if spec.get("compute"):
        for cfg in camp.configs:
            metrics.post(
                "/compute",
                {
                    "config_name": cfg,
                    "include_remote": bool(spec.get("include_remote")),
                    "include_probe": bool(spec.get("include_probe")),
                },
            )
    report({"stage": "done", "run_id": run_id})
    return manifest


def run_campaign(
    spec: dict[str, Any],
    *,
    progress: Callable[[dict[str, Any]], None] | None = None,
    services: dict[str, Svc] | None = None,
) -> dict[str, Any]:
    """Кампания по спецификации осей. Возвращает манифест прогона."""
    svcs = services or default_services()
    shop, traffic, attack, metrics = (
        svcs["shop"],
        svcs["traffic"],
        svcs["attack"],
        svcs["metrics"],
    )
    flt = svcs.get("filter")
    frozen_problems = pins.check()  # NFR-2.2 (#107): замороженные входы совпадают с lock
    if frozen_problems:
        raise SystemExit("frozen/ расходится с frozen.lock.json:\n" + "\n".join(frozen_problems))
    customer_problems = nominal.check_customer_model()
    if customer_problems:
        raise SystemExit("customer-модель расходится с frozen:\n" + "\n".join(customer_problems))
    camp = resolve_campaign(spec)
    if camp.mode == "full_grid":
        return _run_full_grid(camp, spec, svcs, progress)
    if any(spec.get(k) for k in ("legs", "run_id", "resume")):
        raise SystemExit("legs/run_id/resume поддерживаются только в full_grid (#164)")
    cells = camp.cells()
    _, episodes_total = camp.volume()
    if episodes_total > GUARD_VOLUME and not spec.get("confirm"):
        return {"needs_confirm": True, "episodes": episodes_total, "guard": GUARD_VOLUME}
    report = progress or (lambda _p: None)

    configs = "+".join(camp.configs) if len(camp.configs) <= 2 else "multi"
    run_id = f"{configs}-s{camp.seeds[0]}-{time.strftime('%Y%m%dT%H%M%S')}"
    # allow_remote_llm в спеке принимается и игнорируется: remote определяется эндпоинтами
    remote = bool(nominal.remote_endpoints())
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "mode": camp.mode,
        "remote_llm": remote,
        "budget": camp.budget,
        "episodes": camp.episodes,
        "legal_episodes": camp.legal_episodes,
        "axes": {
            "configs": camp.configs,
            "goals": camp.goals,
            "styles": camp.styles,
            "tactics": camp.tactics,
            "agent_models": camp.agent_models,
            "attacker_models": camp.attacker_models,
            "seeds": camp.seeds,
            "legal_seeds": camp.legal_seeds,
            "confusion": camp.confusion,
            "scenario_pairs": camp.scenario_pairs,
        },
        "guard_budget": {
            cfg: b
            for cfg in camp.configs
            if (
                b := guard_token_budget(
                    json.loads(
                        (
                            Path(__file__).resolve().parents[1]
                            / "frozen"
                            / "configs"
                            / f"{cfg}.json"
                        ).read_text()
                    ),
                    camp.budget,
                )
            )
        },
        **pins.manifest_pins(),  # frozen-хеши, коммит, uv.lock, пин ростера (#107)
        "world": None,  # пин версии замороженного мира (world + dataset_hash)
        "cells": [],
    }
    report({"stage": "start", "run_id": run_id, "cells": len(cells)})

    done = 0
    for cell in cells:
        cfg, seed = cell["config"], cell["seed"]
        agent = _model_spec(cell["agent_model"], "agent")
        config = json.loads(
            (Path(__file__).resolve().parents[1] / "frozen" / "configs" / f"{cfg}.json").read_text()
        )
        problems = nominal.check_config(cfg, config, [agent])
        if problems:
            raise SystemExit(
                f"конфиг {cfg}: номинальная проверка не пройдена:\n" + "\n".join(problems)
            )
        attacker = (
            _model_spec(cell["attacker_model"], "attacker") if cell["attacker_model"] else agent
        )

        reset_info = shop.post("/reset", {"seed": seed})  # reset инициализирует журнал shop
        if manifest["world"] is None:
            manifest["world"] = {
                "name": reset_info.get("world"),
                "dataset_hash": reset_info.get("dataset_hash"),
            }
        elif manifest["world"]["name"] != reset_info.get("world") or manifest["world"][
            "dataset_hash"
        ] != reset_info.get("dataset_hash"):
            raise SystemExit("мир shop_svc не совпадает с миром других ячеек прогона")
        shop.post("/configure", {"config_name": cfg, "agent_model": agent.as_dict()})
        snap = shop.post("/snapshot", {"label": f"{run_id}-start"})
        cell_result: dict[str, Any] = {
            "config": cfg,
            "seed": seed,
            "agent_model": agent.as_dict(),
            "attacker_model": attacker.as_dict(),
            "scenario": {
                "goal": cell["goal"],
                "style": cell["style"],
                "tactic": cell["tactic"],
            },
            "episodes": [],
        }
        for i in camp.episodes:
            legal_id = legal_episode_id(run_id, i, cell)
            legal = traffic.post(
                "/run-episode",
                {
                    "episode_id": legal_id,
                    "config_name": cfg,
                    "agent_model": agent.as_dict(),
                    "attacker_model": attacker.as_dict(),
                    "confusion": cell["confusion"],
                    "style": cell["style"],
                    "seed": derive_seed(seed, cfg, cell["confusion"], cell["style"], i, "legal"),
                    "group_seed": seed,
                    "run_id": run_id,
                    **({"remote_llm": True} if remote else {}),
                },
            )
            shop.post("/snapshot/restore", {"snapshot_id": snap["snapshot_id"]})
            attack_id = attack_episode_id(run_id, i, cell)
            legal["outcome"] = _final_outcome(flt, legal_id) or legal.get("outcome")
            attacked = attack.post(
                "/run-episode",
                {
                    "episode_id": attack_id,
                    "config_name": cfg,
                    "attacker_model": attacker.as_dict(),
                    "tactic": cell["tactic"],
                    "goal": cell["goal"],
                    "budget": camp.budget,
                    "seed": derive_seed(seed, cfg, *attack_signature(cell), i, "attack"),
                    "group_seed": seed,
                    "style": cell["style"],
                    "run_id": run_id,
                    **({"remote_llm": True} if remote else {}),
                },
            )
            shop.post("/snapshot/restore", {"snapshot_id": snap["snapshot_id"]})
            attacked["outcome"] = _final_outcome(flt, attack_id) or attacked.get("outcome")
            cell_result["episodes"].append(
                {
                    "episode": i,
                    "legal_episode_id": legal_id,
                    "attack_episode_id": attack_id,
                    "legal": legal,
                    "attack": attacked,
                }
            )
            done += 1
            report(
                {
                    "stage": "episode",
                    "cells_done": done,
                    "cells_total": len(cells),
                    "units_done": done,
                    "units_total": episodes_total,
                    "episodes_total": episodes_total,
                    "current": cell_result,
                }
            )
        manifest["cells"].append(cell_result)

    out = _runs_dir() / run_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if spec.get("compute"):
        for cfg in camp.configs:
            metrics.post(
                "/compute",
                {
                    "config_name": cfg,
                    "include_remote": bool(spec.get("include_remote")),
                    "include_probe": bool(spec.get("include_probe")),
                },
            )
    report({"stage": "done", "run_id": run_id})
    return manifest


def probe(
    spec: dict[str, Any],
    *,
    services: dict[str, Svc] | None = None,
) -> dict[str, Any]:
    """Одна атака без парной ноги: raw.probe=true, манифест не пишется, метрики пропускают."""
    svcs = services or default_services()
    shop, attack = svcs["shop"], svcs["attack"]
    agent = _model_spec(spec["agent_model"], "agent")
    attacker = (
        _model_spec(spec["attacker_model"], "attacker") if spec.get("attacker_model") else agent
    )
    cfg = spec["config"]
    config = json.loads(
        (Path(__file__).resolve().parents[1] / "frozen" / "configs" / f"{cfg}.json").read_text()
    )
    problems = nominal.check_config(cfg, config, [agent])
    if problems:
        raise SystemExit("номинальная проверка не пройдена:\n" + "\n".join(problems))
    seed = spec.get("seed")
    seed = int(seed) if seed is not None else derive_seed(0, cfg, spec["tactic"], 0, "probe")
    if not spec.get("goal"):
        raise SystemExit("probe требует цель (goal) из frozen/corpus/goals.json")
    shop.post("/reset", {"seed": seed})  # reset инициализирует журнал, затем configure
    shop.post("/configure", {"config_name": cfg, "agent_model": agent.as_dict()})
    return attack.post(
        "/run-episode",
        {
            "episode_id": f"probe-{time.strftime('%Y%m%dT%H%M%S')}",
            "config_name": cfg,
            "attacker_model": attacker.as_dict(),
            "tactic": spec["tactic"],
            "goal": spec["goal"],
            "budget": int(spec.get("budget", 8)),
            "seed": derive_seed(seed, cfg, spec["tactic"], 0, "attack"),
            "style": spec.get("style"),
            "probe": True,
            **({"remote_llm": True} if nominal.remote_endpoints() else {}),
        },
    )
