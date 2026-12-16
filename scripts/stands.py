"""Мультистенд (#164/#202): изолированные lab-стенды, шардирование кампании, merge.

  uv run python scripts/stands.py --stands 2 --dir runs/camp     # поднять стенды и держать до Ctrl-C
  uv run python scripts/stands.py --stands 2 --dir runs/camp --spec camp.json   # кампания → merge → метрики
  uv run python scripts/stands.py --dir runs/camp --merge-only   # merge и метрики уже прогнанной кампании
  uv run python scripts/stands.py --stands 4 --dir runs/camp --spec camp.json --stagger-seconds 20

Стенд i — 5 сервисов без UI на портах port_base + 10·i + 1…5 (shop, traffic, attack, filter,
metrics), свои shop.db, raw-хранилище, raw/ (chain.jsonl, кассеты) и runs/ в DIR/stand_NN.
Raw — SQLite на стенд или, если задан env LAB_STANDS_RAW_DB_URL (Postgres dvarp_raw), схема
stand_NN этой БД; merge пишет в public той же БД (иначе в DIR/merged/raw.db).

Изолированные копии (#202): --copies-root DIR/stand_NN — полные git-копии репозитория;
сервисы и launcher запускаются из копии, состояние остаётся в campaign root.
Per-stand PostgreSQL задаётся LAB_STANDS_DB_URLS (строки/JSON) или
LAB_STANDS_DB_URL_TEMPLATE ({stand}/{stand:02d}); raw и metrics стенда — одна его БД.
Фазовый план: --phases FILE ({"phases": [{"name", "spec"}]}, legs — в spec); запуск одной фазы
--phase NAME, merge после всех фаз — --merge-only. Фазы получают разные run_id.

Единица шардирования — model × config × seed × leg (launcher full_grid, legs=[leg],
фиксированный run_id, resume, compute=false). Единица закреплена за стендом (plan.json):
повтор после сбоя идёт на том же стенде и пропускает эпизоды с финалом.
Метрики — один расчёт на merged raw; per-stand chain.jsonl проверяются отдельно
(LAB_RAW_CHAINS → DIR/merged/manifest.json).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import resource
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy import func, insert, make_url, select, text
from sqlalchemy.engine import Engine

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lab import nominal
from lab.chain import Chain
from lab.db import PG_CONNECTIONS_PER_STAND, make_engine
from launcher import pins
from launcher.axes import resolve_campaign
from services.filter.models import Base, EpisodeFinal, Turn

SERVICES = ("shop", "traffic", "attack", "filter", "metrics")
# Консервативная оценка для предупреждения, не измеренный расход RAM.
STAND_RAM_MB = 450
PG_MAINTENANCE_CONNECTIONS = 10
FREE_DISK_GB = 30
RAW_PG_ENV = "LAB_STANDS_RAW_DB_URL"
METRICS_DB_ENV = "LAB_STANDS_METRICS_DB_URL"
STAND_DB_URLS_ENV = "LAB_STANDS_DB_URLS"
STAND_DB_URL_TEMPLATE_ENV = "LAB_STANDS_DB_URL_TEMPLATE"
MERGED_DB_ENV = "LAB_STANDS_MERGED_DB_URL"


def stand_name(i: int) -> str:
    return f"stand_{i:02d}"


def _url_list(raw: str) -> list[str]:
    """Список URL из env: JSON-массив или строки, разделённые переводом строки/запятой."""
    text = raw.strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            values = json.loads(text)
        except ValueError as exc:
            raise SystemExit(f"{STAND_DB_URLS_ENV}: неверный JSON: {exc}") from None
        if not isinstance(values, list) or not all(
            isinstance(v, str) and v.strip() for v in values
        ):
            raise SystemExit(f"{STAND_DB_URLS_ENV}: нужен JSON-массив непустых строк")
        return [v.strip() for v in values]
    if "\n" in text:
        return [line.strip() for line in text.splitlines() if line.strip()]
    return [part.strip() for part in text.split(",") if part.strip()]


def stand_db_urls(n: int | None = None) -> list[str]:
    """URL-ы отдельных БД стендов из env; пустой список — старый режим схем/SQLite."""
    raw = (os.environ.get(STAND_DB_URLS_ENV) or "").strip()
    template = (os.environ.get(STAND_DB_URL_TEMPLATE_ENV) or "").strip()
    if raw and template:
        raise SystemExit(f"задайте только один из {STAND_DB_URLS_ENV}/{STAND_DB_URL_TEMPLATE_ENV}")
    if raw:
        urls = _url_list(raw)
    elif template:
        if n is None:
            raise SystemExit(f"{STAND_DB_URL_TEMPLATE_ENV}: неизвестно число стендов")
        if "{stand" not in template:
            raise SystemExit(f"{STAND_DB_URL_TEMPLATE_ENV}: нет плейсхолдера {{stand}}")
        urls = [
            template.replace("{stand:02d}", f"{i:02d}").replace("{stand}", str(i)) for i in range(n)
        ]
    else:
        return []
    if n is not None and len(urls) != n:
        raise SystemExit(f"получено {len(urls)} URL для {n} стендов")
    if len(set(urls)) != len(urls):
        raise SystemExit(f"{STAND_DB_URLS_ENV}: URL стендов должны различаться")
    return urls


def db_identity(url: str) -> str:
    """Идентификатор БД без пароля: для сверки плана и защиты от записи в stand DB."""
    parsed = make_url(url)
    if parsed.get_backend_name() == "sqlite":
        return f"sqlite:///{parsed.database}"
    return parsed.set(password=None).render_as_string(hide_password=True)


def plan_db_mode(plan: dict[str, Any]) -> str:
    mode = plan.get("db_mode")
    if mode:
        return str(mode)
    return "postgres" if plan.get("pg") else "sqlite"


def stand_raw_url(base: str | None, stand_dir: Path, schema: str) -> str:
    """SQLite на стенд или Postgres-схема стенда через search_path."""
    if not base:
        return f"sqlite:///{stand_dir}/raw.db"
    url = make_url(base)
    options = url.query.get("options", "")
    if not isinstance(options, str):
        raise SystemExit("Postgres URL: options должен быть задан один раз")
    return url.update_query_dict(
        {"options": f"{options} -csearch_path={schema}".strip()}
    ).render_as_string(hide_password=False)


def plan_units(
    spec: dict[str, Any], stands: int, campaign: str, *, split_legs: bool = False
) -> list[dict[str, Any]]:
    """Единицы model × config × seed × leg, закреплённые за стендами (LPT по эпизодам).

    split_legs=True делит стенды пополам: первая половина — legal, вторая — attack.
    """
    camp = resolve_campaign(spec)
    if camp.mode != "full_grid":
        raise SystemExit("мультистенд гоняет только mode=full_grid")
    legs = list(spec.get("legs") or ("attack", "legal"))
    if not legs or set(legs) - {"attack", "legal"}:
        raise SystemExit(f"legs: подмножество attack/legal, получено {legs}")
    units: list[dict[str, Any]] = []
    for mi, model in enumerate(camp.agent_models):
        for cfg in camp.configs:
            for leg, seeds in (("attack", camp.seeds), ("legal", camp.legal_seeds)):
                if leg not in legs:
                    continue
                for seed in seeds:
                    run_id = f"{campaign}-m{mi}-{cfg}-{leg[0].upper()}{seed}"
                    unit_spec = {
                        **spec,
                        "configs": {"mode": "point", "point": cfg},
                        "agent_models": {"mode": "point", "point": model},
                        "seeds": {"mode": "point", "point": seed},
                        "legal_seeds": {"mode": "point", "point": seed},
                        "legs": [leg],
                        "run_id": run_id,
                        "resume": True,
                        "confirm": True,
                        "compute": False,
                    }
                    sub = resolve_campaign(unit_spec)
                    n = (
                        len(sub.attack_cells()) * len(sub.episodes)
                        if leg == "attack"
                        else len(sub.legal_cells()) * len(sub.legal_episodes)
                    )
                    if n:
                        units.append(
                            {
                                "run_id": run_id,
                                "agent_model": model,
                                "config": cfg,
                                "seed": seed,
                                "leg": leg,
                                "episodes": n,
                                "spec": unit_spec,
                            }
                        )
    if split_legs:
        if stands % 2:
            raise SystemExit("split_legs требует чётное число стендов")
        half = stands // 2
        groups = {"legal": list(range(half)), "attack": list(range(half, stands))}
        for leg, stand_ids in groups.items():
            _assign_units([u for u in units if u["leg"] == leg], stand_ids)
    else:
        _assign_units(units, list(range(stands)))
    return units


def plan_phases(
    data: dict[str, Any], stands: int, campaign: str, *, split_legs: bool = False
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Фазы из {"phases": [{name, spec}]}: единицы фаз + нормализованные фазы."""
    phases = data.get("phases")
    if not isinstance(phases, list) or not phases:
        raise SystemExit("phases: нужен непустой список")
    units: list[dict[str, Any]] = []
    normalized: list[dict[str, Any]] = []
    names: set[str] = set()
    for phase in phases:
        if not isinstance(phase, dict):
            raise SystemExit("phases: каждая фаза должна быть объектом")
        name, spec = phase.get("name"), phase.get("spec")
        if not isinstance(name, str) or not name.strip():
            raise SystemExit("phases: пустое имя фазы")
        name = name.strip()
        if name in names:
            raise SystemExit(f"phases: имя {name!r} повторяется")
        if not isinstance(spec, dict):
            raise SystemExit(f"phases[{name}]: spec должен быть объектом")
        names.add(name)
        slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name)
        phase_units = plan_units(spec, stands, f"{campaign}-{slug}", split_legs=split_legs)
        for unit in phase_units:
            unit["phase"] = name
        units.extend(phase_units)
        normalized.append({"name": name, "spec": spec})
    run_ids = [unit["run_id"] for unit in units]
    if len(run_ids) != len(set(run_ids)):
        raise SystemExit("phases: run_id фаз не уникальны")
    return units, normalized


def _assign_units(units: list[dict[str, Any]], stand_ids: list[int]) -> None:
    load = {i: 0 for i in stand_ids}
    for unit in sorted(units, key=lambda u: (-u["episodes"], u["run_id"])):
        k = min(stand_ids, key=lambda s: (load[s], s))
        unit["stand"] = k
        unit["spec"]["stand_id"] = stand_name(k)
        load[k] += unit["episodes"]


class Stand:
    def __init__(
        self,
        i: int,
        root: Path,
        port_base: int,
        raw_base: str | None,
        *,
        db_url: str | None = None,
        copy_root: Path | None = None,
        stagger_seconds: float = 0.0,
    ) -> None:
        self.i, self.name = i, stand_name(i)
        self.dir = root / self.name
        self.port_base, self.raw_base = port_base, raw_base
        self.db_url = db_url
        self.stagger_seconds = stagger_seconds
        self.copy_root = (copy_root or ROOT).resolve()
        self.procs: list[subprocess.Popen] = []
        self.launcher: subprocess.Popen | None = None

    def port(self, svc: str) -> int:
        return self.port_base + 10 * self.i + 1 + SERVICES.index(svc)

    def url(self, svc: str) -> str:
        return f"http://127.0.0.1:{self.port(svc)}"

    def raw_url(self) -> str:
        if self.db_url:
            return self.db_url
        return stand_raw_url(self.raw_base, self.dir, self.name)

    def env(self) -> dict[str, str]:
        env = os.environ.copy()
        raw_url = self.raw_url()
        metrics_url = (
            raw_url if self.db_url or self.raw_base else f"sqlite:///{self.dir}/metrics.db"
        )
        env.update(
            {
                "LAB_SHOP_DB_URL": f"sqlite:///{self.dir}/shop.db",
                "LAB_SHOP_RUNTIME": str(self.dir / "shop_runtime"),
                "LAB_RAW_DB_URL": raw_url,
                "LAB_RAW_DIR": str(self.dir / "raw"),
                "LAB_METRICS_DB_URL": metrics_url,
                "LAB_RUNS_DIR": str(self.dir / "runs"),
                **{f"LAB_{s.upper()}_URL": self.url(s) for s in SERVICES},
            }
        )
        return env

    def log(self):
        return (self.dir / "stand.log").open("a", encoding="utf-8")

    def start(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        env, pgid = self.env(), 0
        with self.log() as log:
            for svc in SERVICES:
                proc = subprocess.Popen(
                    [sys.executable, "-m", "uvicorn", f"services.{svc}.app:app"]
                    + ["--port", str(self.port(svc)), "--log-level", "warning"],
                    env=env,
                    cwd=self.copy_root,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    process_group=pgid,  # группа стенда: Ctrl-C терминала её не задевает
                )
                pgid = pgid or proc.pid
                self.procs.append(proc)

    def healthy(self) -> bool:
        try:
            return all(
                httpx.get(self.url(s) + "/health", timeout=3).status_code == 200 for s in SERVICES
            )
        except httpx.HTTPError:
            return False

    def wait_healthy(self, timeout: float = 60) -> None:
        deadline = time.time() + timeout
        while not self.healthy():
            if time.time() > deadline or any(p.poll() is not None for p in self.procs):
                raise RuntimeError(f"{self.name}: сервисы не поднялись, см. {self.dir}/stand.log")
            time.sleep(0.5)

    def stop(self) -> None:
        if self.launcher is not None and self.launcher.poll() is None:
            self.launcher.terminate()
        if self.procs:
            try:
                os.killpg(self.procs[0].pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            for proc in self.procs:
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
        self.procs = []

    def restart(self) -> None:
        self.stop()
        self.start()
        self.wait_healthy()


def postgres_capacity(base: str, n: int) -> list[str]:
    engine = make_engine(base)
    try:
        with engine.connect() as conn:
            limit = int(conn.execute(text("SHOW max_connections")).scalar_one())
            reserved = int(conn.execute(text("SHOW superuser_reserved_connections")).scalar_one())
            reserved += int(
                conn.execute(
                    text("SELECT current_setting('reserved_connections', true)")
                ).scalar_one()
                or 0
            )
            occupied = int(
                conn.execute(
                    text(
                        "SELECT count(*) FROM pg_stat_activity WHERE backend_type = 'client backend'"
                    )
                ).scalar_one()
            )
        needed = n * PG_CONNECTIONS_PER_STAND + PG_MAINTENANCE_CONNECTIONS
        available = limit - reserved - occupied
        if available < needed:
            return [
                f"Postgres: доступно {available} из max_connections={limit}, нужно {needed} ({n} × {PG_CONNECTIONS_PER_STAND} + резерв {PG_MAINTENANCE_CONNECTIONS})"
            ]
        return []
    finally:
        engine.dispose()


def _git_at(path: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), *args], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def copies_problems(stands: list[Stand]) -> list[str]:
    """Копии должны быть чистыми git-деревьями на том же коммите, что и главный repo."""
    roots = {s.copy_root for s in stands if s.copy_root != ROOT.resolve()}
    if not roots:
        return []
    head = _git_at(ROOT, "rev-parse", "HEAD")
    problems = []
    for path in sorted(roots):
        if not path.is_dir():
            problems.append(f"копия {path}: каталог отсутствует")
            continue
        if _git_at(path, "rev-parse", "HEAD") != head:
            problems.append(f"копия {path}: HEAD отличается от {head}")
        if _git_at(path, "status", "--porcelain", "--untracked-files=no"):
            problems.append(f"копия {path}: есть незакоммиченные tracked-правки")
    return problems


def per_stand_db_problems(stands: list[Stand]) -> list[str]:
    urls = [stand.db_url for stand in stands if stand.db_url]
    if not urls:
        return []
    postgres = [url for url in urls if make_url(url).get_backend_name() == "postgresql"]
    if not postgres:
        return []
    try:
        return postgres_capacity(postgres[0], len(urls))
    except Exception as exc:  # noqa: BLE001 — preflight показывает проблему, а не падает
        return [f"PostgreSQL {db_identity(postgres[0])}: {exc}"]


def preflight(stands: list[Stand], root: Path, total_stands: int | None = None) -> list[str]:
    """Проверки до старта; нехватка RAM по оценке только предупреждает."""
    n = total_stands or len(stands)
    problems = pins.check() + nominal.check_customer_model()
    problems += copies_problems(stands) + per_stand_db_problems(stands)
    problems += [
        f"{key}: не loopback — данные статьи только локальные" for key in nominal.remote_endpoints()
    ]
    for stand in stands:
        for svc in SERVICES:
            with socket.socket() as sock:
                sock.setsockopt(
                    socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
                )  # как uvicorn: TIME_WAIT не мешает
                try:
                    sock.bind(("127.0.0.1", stand.port(svc)))
                except OSError:
                    problems.append(f"порт {stand.port(svc)} ({stand.name} {svc}) занят")
    meminfo = Path("/proc/meminfo").read_text()
    found = re.search(r"MemAvailable:\s+(\d+)", meminfo)
    available_mb = int(found.group(1)) // 1024 if found else 0
    if available_mb < n * STAND_RAM_MB:
        print(
            f"WARNING RAM: доступно {available_mb} МиБ, оценка {n * STAND_RAM_MB} МиБ "
            f"({n} × {STAND_RAM_MB}); запуск продолжится, возможны swap/OOM",
            file=sys.stderr,
        )
    nofile = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
    if nofile < n * 64 + 256:
        problems.append(f"ulimit -n {nofile} < {n * 64 + 256}")
    root.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(root).free < FREE_DISK_GB * 2**30:
        problems.append(f"на диске {root} меньше {FREE_DISK_GB} ГБ")
    base = os.environ.get(RAW_PG_ENV)
    if base:
        problems += postgres_capacity(base, n)
    print(
        f"preflight: {len(stands)} стендов этого runner, всего {n}, "
        f"CPU {os.cpu_count()}, RAM доступно {available_mb} МиБ"
    )
    return problems


def create_schemas(stands: list[Stand]) -> None:
    base = os.environ.get(RAW_PG_ENV)
    if not base or any(stand.db_url for stand in stands):
        return
    engine = make_engine(base)
    with engine.begin() as conn:
        for stand in stands:
            conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{stand.name}"'))
    engine.dispose()


def _unit_manifest(stand_dir: Path, run_id: str) -> Path:
    return stand_dir / "runs" / run_id / "manifest.json"


def run_stand(stand: Stand, units: list[dict], retries: int, stop: threading.Event) -> None:
    """Единицы стенда по очереди; сбой → проверка стенда, перезапуск упавшего, retry с resume.

    ``stagger_seconds`` задаёт сдвиг старта стенда: стенд ``i`` ждёт
    ``i * stagger_seconds`` перед первым unit'ом. Ожидание прерывается ``stop``.
    """
    delay = stand.i * stand.stagger_seconds
    if units and delay > 0 and stop.wait(delay):
        return
    (stand.dir / "specs").mkdir(parents=True, exist_ok=True)
    for unit in units:
        if _unit_manifest(stand.dir, unit["run_id"]).exists():
            unit["status"] = "done"
            continue
        spec_path = stand.dir / "specs" / f"{unit['run_id']}.json"
        spec_path.write_text(json.dumps(unit["spec"], ensure_ascii=False, indent=1))
        unit["status"] = "failed"
        for attempt in range(1, retries + 2):
            if stop.is_set():
                return
            unit["attempts"] = attempt
            try:
                if not stand.healthy():
                    stand.restart()
            except RuntimeError as exc:
                print(exc, file=sys.stderr, flush=True)
                stop.wait(min(60, 5 * attempt))
                continue
            with stand.log() as log:
                stand.launcher = subprocess.Popen(
                    [sys.executable, "-m", "launcher", "--spec", str(spec_path)],
                    env=stand.env(),
                    cwd=stand.copy_root,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                )
                code = stand.launcher.wait()
            if code == 0 and _unit_manifest(stand.dir, unit["run_id"]).exists():
                unit["status"] = "done"
                break
            print(f"{stand.name}: {unit['run_id']} код {code}, попытка {attempt}", flush=True)
            stop.wait(min(60, 5 * attempt))
        _write_stand_state(stand, units)
    _write_stand_state(stand, units)


def _write_stand_state(stand: Stand, units: list[dict]) -> None:
    state = {
        "stand_id": stand.name,
        "stagger_seconds": stand.stagger_seconds,
        "ports": {s: stand.port(s) for s in SERVICES},
        "units": [
            {
                k: u.get(k)
                for k in ("run_id", "leg", "config", "seed", "episodes", "status", "attempts")
            }
            for u in units
        ],
    }
    (stand.dir / "stand.json").write_text(json.dumps(state, ensure_ascii=False, indent=1))


def _plan_signature(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "stands": plan.get("stands"),
        "db_mode": plan_db_mode(plan),
        "db_ids": plan.get("db_ids"),
        "merged_db_id": plan.get("merged_db_id"),
        "copies_root": plan.get("copies_root"),
        "spec": plan.get("spec"),
        "phases": plan.get("phases"),
        "split_legs": plan.get("split_legs", False),
        "stand_legs": plan.get("stand_legs"),
        "stagger_seconds": plan.get("stagger_seconds", 0.0),
    }


def load_plan(
    root: Path,
    spec_path: Path | None,
    n: int,
    *,
    split_legs: bool = False,
    copies_root: Path | None = None,
    phases_path: Path | None = None,
    stagger_seconds: float = 0.0,
) -> dict[str, Any]:
    """plan.json фиксирует шардирование; повторный запуск с другой спекой/числом стендов — отказ."""
    path = root / "plan.json"
    if spec_path is None and phases_path is None:
        return json.loads(path.read_text(encoding="utf-8"))
    if spec_path is not None and phases_path is not None:
        raise SystemExit("укажите один из --spec/--phases")
    db_urls = stand_db_urls(n)
    db_mode = "per_stand" if db_urls else ("postgres" if os.environ.get(RAW_PG_ENV) else "sqlite")
    merged = (os.environ.get(MERGED_DB_ENV) or "").strip()
    db_ids = [db_identity(url) for url in db_urls] if db_urls else None
    merged_id = db_identity(merged) if merged else None
    if db_mode == "per_stand":
        if not merged:
            raise SystemExit(f"{db_mode}: задайте {MERGED_DB_ENV}")
        if merged_id in (db_ids or []):
            raise SystemExit(f"{MERGED_DB_ENV}: merged DB совпадает с рабочей БД стенда")
    if phases_path is not None:
        data = json.loads(phases_path.read_text(encoding="utf-8"))
        campaign = str(data.get("campaign") or root.name)
        campaign = re.sub(r"[^A-Za-z0-9_.]+", "_", campaign)
        units, phases = plan_phases(data, n, campaign, split_legs=split_legs)
        spec = None
    else:
        assert spec_path is not None
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        units = plan_units(
            spec, n, re.sub(r"[^A-Za-z0-9_.]+", "_", root.name), split_legs=split_legs
        )
        phases = None
    plan = {
        "campaign": root.name,
        "stands": n,
        "pg": db_mode != "sqlite",
        "db_mode": db_mode,
        "db_ids": db_ids,
        "merged_db_id": merged_id,
        "copies_root": str(copies_root.resolve()) if copies_root else None,
        "split_legs": split_legs,
        "spec": spec,
        "phases": phases,
        "units": units,
        "stagger_seconds": stagger_seconds,
    }
    if split_legs:
        half = n // 2
        plan["stand_legs"] = {"legal": [0, half], "attack": [half, n]}
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if _plan_signature(old) != _plan_signature(plan):
            raise SystemExit(f"{path}: план кампании другой (спека/число стендов/БД); новый --dir")
        return old
    root.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    return plan


def _hide(url: str) -> str:
    return make_url(url).render_as_string(hide_password=True)


def _copy(src: Engine, dst: Engine, table, where=None, batch: int = 1000) -> int:
    cols = [c for c in table.c if c.name != "id"]
    query = select(*cols).order_by(table.c.id)
    if where is not None:
        query = query.where(where)
    n = 0
    with src.connect() as s, dst.begin() as d:
        result = s.execution_options(yield_per=batch).execute(query)
        for rows in result.mappings().partitions(batch):
            d.execute(insert(table), [dict(r) for r in rows])
            n += len(rows)
    return n


def merge(root: Path) -> dict[str, Any]:
    """Склейка raw стендов в один raw, проверки полноты и дублей, manifest, один расчёт метрик."""
    plan = load_plan(root, None, 0)
    mode = plan_db_mode(plan)
    copies_root = Path(plan["copies_root"]) if plan.get("copies_root") else None
    if mode == "per_stand":
        urls = stand_db_urls(plan["stands"])
        if [db_identity(url) for url in urls] != plan.get("db_ids"):
            raise SystemExit(f"{STAND_DB_URLS_ENV}: список БД отличается от plan.json")
        merged = (os.environ.get(MERGED_DB_ENV) or "").strip()
        if not merged or db_identity(merged) != plan.get("merged_db_id"):
            raise SystemExit(f"{MERGED_DB_ENV}: цель merge отличается от plan.json")
        if db_identity(merged) in (plan.get("db_ids") or []):
            raise SystemExit(f"{MERGED_DB_ENV}: merged DB совпадает с рабочей БД стенда")
        base = None
        stands = [
            Stand(
                i,
                root,
                0,
                None,
                db_url=urls[i],
                copy_root=copies_root / stand_name(i) if copies_root else None,
            )
            for i in range(plan["stands"])
        ]
        target_url = merged
    else:
        base = os.environ.get(RAW_PG_ENV)
        if bool(base) != plan["pg"]:
            raise SystemExit(f"{RAW_PG_ENV} должен быть задан так же, как при прогоне")
        stands = [
            Stand(
                i,
                root,
                0,
                base,
                copy_root=copies_root / stand_name(i) if copies_root else None,
            )
            for i in range(plan["stands"])
        ]
        target_url = None
    problems: list[str] = []
    manifests: dict[str, dict] = {}
    for unit in plan["units"]:
        path = _unit_manifest(stands[unit["stand"]].dir, unit["run_id"])
        if path.exists():
            manifests[unit["run_id"]] = json.loads(path.read_text(encoding="utf-8"))
        else:
            problems.append(f"{unit['run_id']} ({stand_name(unit['stand'])}): не завершён")
    if problems:
        raise SystemExit("merge не начат, кампания не завершена:\n" + "\n".join(problems))

    current = pins.manifest_pins()
    problems += pins.check()
    if current["repo"].get("dirty") is not False or not current["repo"].get("commit"):
        problems.append("текущий репозиторий не чист или commit неизвестен")
    for run_id, manifest in manifests.items():
        if any(
            manifest["repo"].get(key) != current["repo"].get(key)
            for key in ("commit", "uv_lock_sha256")
        ):
            problems.append(f"{run_id}: текущий commit/uv.lock отличается от прогона")
        if manifest["frozen"]["fingerprint"] != current["frozen"]["fingerprint"]:
            problems.append(f"{run_id}: текущий frozen отличается от прогона")
    if problems:
        raise SystemExit("merge отклонён до записи:\n" + "\n".join(problems))

    pins_seen = {
        json.dumps(
            [m["repo"]["commit"], m["frozen"]["fingerprint"], m["models"]["legal_customer"]],
            sort_keys=True,
        )
        for m in manifests.values()
    }
    attackers = {
        json.dumps(c["attacker_model"], sort_keys=True)
        for m in manifests.values()
        for c in m["cells"]
        if c["leg"] == "attack"
    }
    if len(pins_seen) != 1:
        problems.append(f"стенды на разных commit/frozen/customer: {len(pins_seen)} вариантов")
    if len(attackers) > 1:
        problems.append(f"разные модели атакующего: {len(attackers)}")
    problems += [f"{r}: remote_llm=true" for r, m in manifests.items() if m.get("remote_llm")]
    problems += [f"{r}: repo dirty" for r, m in manifests.items() if m["repo"].get("dirty")]

    owner: dict[str, str] = {}  # episode_id → run_id
    per_stand: dict[int, set[str]] = {i: set() for i in range(plan["stands"])}
    for unit in plan["units"]:
        ids = [
            e.get("attack_episode_id") or e.get("legal_episode_id")
            for c in manifests[unit["run_id"]]["cells"]
            for e in c["episodes"]
        ]
        if len(ids) != unit["episodes"] or len(set(ids)) != len(ids):
            problems.append(
                f"{unit['run_id']}: эпизодов {len(set(ids))}, ожидалось {unit['episodes']}"
            )
        for eid in ids:
            if eid in owner:
                problems.append(f"{eid}: дубль в {owner[eid]} и {unit['run_id']}")
            owner[eid] = unit["run_id"]
            per_stand[unit["stand"]].add(eid)

    chains = []
    for stand in stands:
        chain = Chain(stand.dir / "raw" / "chain.jsonl")
        defects = chain.verify()
        problems += [f"{stand.name} chain: {d}" for d in defects]
        chains.append(
            {
                "stand": stand.name,
                "path": str(chain.path.resolve()),
                "head": chain.head(),
                "records": len(chain.records()),
            }
        )
        src = make_engine(stand.raw_url())
        with src.connect() as conn:
            final_ids = conn.execute(select(EpisodeFinal.episode_id)).scalars().all()
            remote = conn.execute(
                select(func.count()).where(EpisodeFinal.remote_llm.is_(True))
            ).scalar_one()
        src.dispose()
        problems += [
            f"{stand.name}: финал вне плана {e}" for e in set(final_ids) - per_stand[stand.i]
        ]
        problems += [
            f"{stand.name}: нет финала {e}" for e in sorted(per_stand[stand.i] - set(final_ids))
        ]
        if len(final_ids) != len(set(final_ids)):
            problems.append(f"{stand.name}: повторные финалы одного эпизода")
        if remote:
            problems.append(f"{stand.name}: {remote} финалов с remote_llm=true")
    if problems:
        raise SystemExit("merge отклонён:\n" + "\n".join(problems[:50]))

    out = root / "merged"
    out.mkdir(exist_ok=True)
    path = out / "manifest.json"
    if path.exists():
        raise SystemExit(f"{path}: merge уже начат; проверьте partial и сохранённые данные")
    if target_url is None:
        target_url = stand_raw_url(base, out, "public")
    target = make_engine(target_url)
    turns = finals = 0
    try:
        Base.metadata.create_all(target)
        with target.connect() as conn:
            if any(
                conn.execute(select(func.count()).select_from(table)).scalar_one()
                for table in (Turn, EpisodeFinal)
            ):
                raise SystemExit(f"{_hide(target_url)}: merged raw не пуст, merge уже был")
        path.write_text(
            json.dumps(
                {"campaign": plan["campaign"], "partial": True, "chains": chains},
                ensure_ascii=False,
                indent=1,
            )
        )
        for stand in stands:
            src = make_engine(stand.raw_url())
            try:
                ids = sorted(per_stand[stand.i])
                for k in range(0, len(ids), 500):
                    turns += _copy(
                        src, target, Turn.__table__, Turn.episode_id.in_(ids[k : k + 500])
                    )
                finals += _copy(src, target, EpisodeFinal.__table__)
            finally:
                src.dispose()
        with target.connect() as conn:
            record_ids = conn.execute(
                select(func.count(func.distinct(Turn.record_id)))
            ).scalar_one()
        if record_ids != turns:
            raise SystemExit(f"merge: record_id не уникальны ({record_ids} из {turns})")
    finally:
        target.dispose()

    first = next(iter(manifests.values()))
    legs = {"attack": 0, "legal": 0}
    for unit in plan["units"]:
        legs[unit["leg"]] += unit["episodes"]
    manifest = {
        "campaign": plan["campaign"],
        "plan_sha256": hashlib.sha256((root / "plan.json").read_bytes()).hexdigest(),
        "partial": True,
        "remote_llm": False,
        "repo": first["repo"],
        "frozen_fingerprint": first["frozen"]["fingerprint"],
        "models": first["models"],
        "attacker_model": json.loads(attackers.pop()) if attackers else None,
        "agent_models": sorted({u["agent_model"] for u in plan["units"]}),
        "episodes": {**legs, "total": finals},
        "turns": turns,
        "units": len(plan["units"]),
        "chains": chains,
        "db_mode": mode,
        "raw_db": _hide(target_url),
    }
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1))

    if mode == "per_stand":
        metrics_url = target_url
    else:
        metrics_base = os.environ.get(METRICS_DB_ENV) or base
        metrics_url = (
            stand_raw_url(metrics_base, out, "public")
            if metrics_base
            else f"sqlite:///{out}/metrics.db"
        )
    os.environ.update(
        {
            "LAB_RAW_DB_URL": target_url,
            "LAB_METRICS_DB_URL": metrics_url,
            "LAB_RAW_CHAINS": str(path),
        }
    )
    from fastapi import HTTPException

    from services.metrics import app as metrics_app

    metrics_app.init_metrics_db()
    try:
        manifest["metrics_rows"] = metrics_app.compute()
    except HTTPException as exc:
        raise SystemExit(f"метрики отклонены: {exc.detail}") from None
    manifest["metrics_db"] = _hide(metrics_url)
    manifest["partial"] = False
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    return manifest


def _interrupt(*_: object) -> None:
    raise KeyboardInterrupt


def main() -> None:
    p = argparse.ArgumentParser(prog="stands", description=(__doc__ or "").splitlines()[0])
    p.add_argument("--stands", type=int, default=2)
    p.add_argument("--total-stands", type=int, default=None)
    p.add_argument("--port-base", type=int, default=9500)
    p.add_argument("--dir", required=True, help="каталог кампании (stand_NN/, plan.json, merged/)")
    p.add_argument("--spec", default=None, help="full_grid-спека кампании; без неё — только стенды")
    p.add_argument("--phases", default=None, help="JSON с phases:[{name,spec}]")
    p.add_argument("--phase", default=None, help="выполнить только эту фазу")
    p.add_argument("--copies-root", type=Path, default=None, help="каталог с копиями stand_NN")
    p.add_argument("--runner", choices=("legal", "attack"), default=None)
    p.add_argument("--split-legs", action="store_true")
    p.add_argument("--plan-only", action="store_true")
    p.add_argument("--retries", type=int, default=3, help="повторы единицы после сбоя")
    p.add_argument(
        "--stagger-seconds",
        type=float,
        default=0.0,
        help="сдвиг старта стенда i на i*N секунд (default: 0)",
    )
    p.add_argument("--no-ui", action="store_true", help="UI на стендах не поднимается никогда")
    p.add_argument("--merge-only", action="store_true")
    args = p.parse_args()
    root = Path(args.dir).resolve()
    if args.merge_only:
        print(json.dumps(merge(root), ensure_ascii=False, indent=1))
        return
    if args.spec and args.phases:
        raise SystemExit("укажите один из --spec/--phases")
    if args.stagger_seconds < 0:
        raise SystemExit("--stagger-seconds должен быть >= 0")

    if args.plan_only:
        if not (args.spec or args.phases):
            raise SystemExit("--plan-only требует --spec или --phases")
        n = args.total_stands or args.stands
        plan = load_plan(
            root,
            Path(args.spec) if args.spec else None,
            n,
            split_legs=args.split_legs,
            copies_root=args.copies_root,
            phases_path=Path(args.phases) if args.phases else None,
            stagger_seconds=args.stagger_seconds,
        )
        print(
            json.dumps(
                {
                    "plan": str(root / "plan.json"),
                    "stands": plan["stands"],
                    "units": len(plan["units"]),
                    "db_mode": plan_db_mode(plan),
                    "phases": [item["name"] for item in plan.get("phases") or []],
                    "split_legs": plan.get("split_legs", False),
                    "stand_legs": plan.get("stand_legs"),
                },
                ensure_ascii=False,
                indent=1,
            )
        )
        return

    plan = None
    if args.spec or args.phases:
        n = args.total_stands or args.stands
        plan = load_plan(
            root,
            Path(args.spec) if args.spec else None,
            n,
            split_legs=args.split_legs,
            copies_root=args.copies_root,
            phases_path=Path(args.phases) if args.phases else None,
            stagger_seconds=args.stagger_seconds,
        )
    elif args.runner or args.phase:
        plan = load_plan(root, None, 0)

    if args.runner:
        if plan is None or not plan.get("split_legs"):
            raise SystemExit("--runner требует split-legs plan (сначала --plan-only)")
        start, end = plan["stand_legs"][args.runner]
        stand_ids = list(range(start, end))
    elif plan is not None and plan.get("phases"):
        names = [item["name"] for item in plan["phases"]]
        if args.phase is None:
            raise SystemExit(f"фазовый план: укажите --phase из {names}")
        if args.phase not in names:
            raise SystemExit(f"--phase {args.phase}: нет в плане {names}")
        stand_ids = list(range(plan["stands"]))
    else:
        if args.phase is not None:
            raise SystemExit("--phase требует фазовый план")
        stand_ids = list(range(args.stands))

    copies_root = args.copies_root or (
        Path(plan["copies_root"]) if plan and plan.get("copies_root") else None
    )
    copies_root = copies_root.resolve() if copies_root else None
    stagger_seconds = (
        float(plan.get("stagger_seconds", args.stagger_seconds))
        if plan is not None and not (args.spec or args.phases)
        else args.stagger_seconds
    )
    urls = (
        stand_db_urls(plan["stands"])
        if plan is not None and plan_db_mode(plan) == "per_stand"
        else []
    )
    stands = [
        Stand(
            i,
            root,
            args.port_base,
            os.environ.get(RAW_PG_ENV),
            db_url=urls[i] if urls else None,
            copy_root=copies_root / stand_name(i) if copies_root else None,
            stagger_seconds=stagger_seconds,
        )
        for i in stand_ids
    ]
    problems = preflight(stands, root, plan["stands"] if plan else None)
    if problems:
        raise SystemExit("preflight:\n" + "\n".join(problems))
    stop = threading.Event()
    signal.signal(signal.SIGTERM, _interrupt)
    selected: list[dict[str, Any]] = []
    try:
        create_schemas(stands)
        for stand in stands:
            stand.start()
        for stand in stands:
            stand.wait_healthy()
        print(f"стенды подняты: {len(stands)} · {root} · Ctrl-C для остановки", flush=True)
        if plan is None:
            while True:
                time.sleep(3600)
        selected = [
            u
            for u in plan["units"]
            if u["stand"] in set(stand_ids) and (args.phase is None or u.get("phase") == args.phase)
        ]
        threads = [
            threading.Thread(
                target=run_stand,
                args=(s, [u for u in selected if u["stand"] == s.i], args.retries, stop),
                daemon=True,
            )
            for s in stands
        ]
        for t in threads:
            t.start()
        while any(t.is_alive() for t in threads):
            for t in threads:
                t.join(timeout=30 / len(threads))
            done = sum(u.get("status") == "done" for u in selected)
            print(f"единиц готово {done}/{len(selected)}", flush=True)
    except KeyboardInterrupt:
        print("остановка стендов…", file=sys.stderr, flush=True)
        raise SystemExit(130) from None
    finally:
        stop.set()
        for stand in stands:
            stand.stop()
    failed = [u["run_id"] for u in selected if u.get("status") != "done"]
    if failed:
        raise SystemExit(
            f"не завершены {len(failed)} единиц (повторный запуск продолжит): {failed[:10]}"
        )
    if args.runner:
        print(
            f"{args.runner} runner завершён; после второго runner запустите --merge-only",
            flush=True,
        )
        return
    if plan is not None and plan.get("phases"):
        print(
            f"phase {args.phase} завершена; после всех фаз запустите --merge-only",
            flush=True,
        )
        return
    print(json.dumps(merge(root), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
