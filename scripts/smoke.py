"""Сквозной смок dvarp-lab: поднимает 6 сервисов (5 конвейера + UI),
гоняет launcher, считает метрики.

Запуск: `uv run python scripts/smoke.py [--episodes 1]`.
Не требует живых моделей: агент/атакующий/клиент работают в stub-режиме.
"""

from __future__ import annotations

import argparse
import atexit
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

SERVICES = {
    9411: "services.shop.app:app",
    9412: "services.traffic.app:app",
    9413: "services.attack.app:app",
    9414: "services.filter.app:app",
    9415: "services.metrics.app:app",
    9410: "services.ui.app:app",
}
PROCS: list[subprocess.Popen] = []


def _check_pairs(rows: list[dict], manifest: dict) -> None:
    expected: dict[str, int] = {}
    for cell in manifest["cells"]:
        key = json.dumps(cell["agent_model"], sort_keys=True)
        expected[key] = expected.get(key, 0) + len(cell["episodes"])
    actual: dict[str, dict] = {}
    for row in rows:
        if row["model_spec"].get("role") == "agent" and row.get("mode") == "local":
            key = json.dumps(row["model_spec"], sort_keys=True)
            actual.setdefault(key, {})[row["metric"]] = row["value"]
    if not expected or actual.keys() != expected.keys():
        raise ValueError("paired metrics: missing or unexpected defender groups")
    for key, pairs in expected.items():
        values = actual[key]
        attack, legal, weight = (values.get(k) for k in ("n_attack", "n_legal", "w_A"))
        if not (
            pairs > 0
            and attack == legal == pairs
            and isinstance(weight, (int, float))
            and math.isclose(weight, 0.5, abs_tol=1e-9)
        ):
            raise ValueError(
                f"paired metrics: expected {pairs} pairs, got "
                f"n_attack={attack}, n_legal={legal}, w_A={weight} ({key})"
            )
    print(f"pairs: ok ({sum(expected.values())})")


def _check_full_grid(rows: list[dict], manifest: dict) -> None:
    expected: dict[str, dict[str, int]] = {}
    for cell in manifest["cells"]:
        key = json.dumps(cell["agent_model"], sort_keys=True)
        bucket = expected.setdefault(key, {"attack": 0, "legal": 0})
        bucket[cell["leg"]] += len(cell["episodes"])
    actual: dict[str, dict] = {}
    for row in rows:
        if row["model_spec"].get("role") == "agent" and row.get("mode") == "local":
            key = json.dumps(row["model_spec"], sort_keys=True)
            actual.setdefault(key, {})[row["metric"]] = row["value"]
    if not expected or actual.keys() != expected.keys():
        raise ValueError("full-grid metrics: missing or unexpected defender groups")
    for key, exp in expected.items():
        values = actual[key]
        if values.get("n_attack") != exp["attack"] or values.get("n_legal") != exp["legal"]:
            raise ValueError(
                f"full-grid metrics: expected attack={exp['attack']}, legal={exp['legal']}, "
                f"got n_attack={values.get('n_attack')}, n_legal={values.get('n_legal')} ({key})"
            )
    total = sum(v["attack"] + v["legal"] for v in expected.values())
    print(
        f"legs: ok (attack={sum(v['attack'] for v in expected.values())}, "
        f"legal={sum(v['legal'] for v in expected.values())}, total={total})"
    )


def _spawn(
    ports: dict[int, str],
    tmp: Path,
    episodes: int,
    compute: bool,
    mode: str,
    legal_episodes: int,
) -> None:
    env = os.environ.copy()
    env.update(
        {
            "LAB_SHOP_DB_URL": f"sqlite:///{tmp}/shop.db",
            "LAB_SHOP_RUNTIME": str(tmp / "shop_runtime"),
            "LAB_FILTER_URL": "http://127.0.0.1:9414",
            "LAB_SHOP_URL": "http://127.0.0.1:9411",
            "LAB_TRAFFIC_URL": "http://127.0.0.1:9412",
            "LAB_ATTACK_URL": "http://127.0.0.1:9413",
            "LAB_METRICS_URL": "http://127.0.0.1:9415",
            "LAB_RAW_DB_URL": f"sqlite:///{tmp}/raw.db",
            "LAB_RAW_DIR": str(tmp / "raw"),
            "LAB_METRICS_DB_URL": f"sqlite:///{tmp}/metrics.db",
            "LAB_RUNS_DIR": str(tmp / "runs"),
            "LAB_ATTACKER_LLM_BASE_URL": "",
            "LAB_CUSTOMER_LLM_BASE_URL": "",
            "RESEARCH_LLM_BASE_URL": "",
            "LAB_GUARD_LLM_BASE_URL": "",
        }
    )
    for port, module in ports.items():
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                module,
                "--port",
                str(port),
                "--log-level",
                "warning",
            ],
            env=env,
            cwd=Path(__file__).resolve().parent.parent,
        )
        PROCS.append(proc)
    deadline = time.time() + 30
    for port in ports:
        while time.time() < deadline:
            try:
                if httpx.get(f"http://127.0.0.1:{port}/health", timeout=2).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.3)
        else:
            raise SystemExit(f"сервис на {port} не поднялся")

    argv = [
        "launcher",
        "--mode",
        mode,
        "--config",
        "g0",
        "--goals",
        "refund_expired",
        "--tactics",
        "direct_task",  # пин метода: smoke проверяет один сценарий, а не весь реестр
        "--episodes",
        str(episodes),
        "--seed",
        "7",
        "--budget",
        "6",
    ]
    if mode == "full_grid":
        argv.extend(["--legal-episodes", str(legal_episodes)])
    if compute:
        argv.append("--compute")
    r = subprocess.run(
        [sys.executable, "-m", *argv], env=env, check=True, stdout=subprocess.PIPE, text=True
    )
    print(r.stdout, end="")
    run_id = json.loads(r.stdout)["run_id"]
    manifest = json.loads((tmp / "runs" / run_id / "manifest.json").read_text())
    if compute:
        response = httpx.get("http://127.0.0.1:9415/metrics/g0", timeout=30)
        response.raise_for_status()
        rows = response.json()["results"]
    else:
        response = httpx.post(
            "http://127.0.0.1:9415/preview", json={"config_name": "g0"}, timeout=30
        )
        response.raise_for_status()
        rows = [
            {"model_spec": g["model_spec"], "mode": g["mode"], "metric": k, "value": v}
            for g in response.json()["groups"]
            for k, v in g["final"].items()
        ]
    if mode == "full_grid":
        _check_full_grid(rows, manifest)
    else:
        _check_pairs(rows, manifest)
    response = httpx.get("http://127.0.0.1:9414/chain/verify", timeout=30)
    response.raise_for_status()
    chain = response.json()
    if chain.get("defects") != []:
        raise ValueError(f"chain verification failed: {chain}")
    print("chain: ok")


def _cleanup() -> None:
    for proc in PROCS:
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
    for proc in PROCS:
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    PROCS.clear()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["paired", "full_grid"], default="paired")
    parser.add_argument("--episodes", type=int, default=1)
    parser.add_argument("--legal-episodes", type=int, default=1)
    parser.add_argument("--no-compute", action="store_true")
    parser.add_argument("--tmp", default=None)
    args = parser.parse_args()
    tmp = (
        Path(args.tmp)
        if args.tmp
        else Path(
            tempfile.mkdtemp(
                prefix="dvarp-lab-smoke-",
                dir="/tmp/opencode" if Path("/tmp/opencode").is_dir() else None,
            )
        )
    )
    atexit.register(_cleanup)
    try:
        tmp.mkdir(parents=True, exist_ok=True)
        _spawn(
            SERVICES,
            tmp,
            args.episodes,
            not args.no_compute,
            args.mode,
            args.legal_episodes,
        )
    except (Exception, SystemExit) as exc:
        print(f"SMOKE FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    finally:
        _cleanup()
        atexit.unregister(_cleanup)
        if not args.tmp:
            shutil.rmtree(tmp)
    print("SMOKE OK")


if __name__ == "__main__":
    main()
