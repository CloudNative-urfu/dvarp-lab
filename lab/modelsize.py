"""Проверка размера LLM по NFR-2.6 — общий lab-хелпер (issue #108, REQ-25).

Локальные модели (агент shop, легальный клиент, атакующий) обязаны укладываться
в предел 16B параметров включительно. Размер берётся из явной переменной
окружения `*_PARAMS_B`, иначе из имени модели (`…-9b`, `…_86m`); неизвестный
размер — отказ (fail-closed). Не-локальный эндпоинт (remote-верификация,
инвариант 8c) предел не применяет — прогон маркируется и в метрики статьи
не идёт. Перенесено из services/shop/llm/settings.py (#108).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from lab.nominal import is_local_url

SIZE_TARGET_B = 16.0  # предел NFR-2.6 (ревизия канона 2026-11-12: до 16B)

DEFAULT_ENV = "RESEARCH_LLM_PARAMS_B"

_SIZE_RE = re.compile(r"(?<![a-z0-9.])(\d+(?:\.\d+)?)\s*([bm])(?![a-z])", re.IGNORECASE)


class ModelSizeError(RuntimeError):
    """Размер модели неизвестен или больше предела NFR-2.6 (fail-closed)."""


def parse_params_b(model_name: str) -> float | None:
    """Размер модели в миллиардах параметров по имени: `qwen3.5-9b` → 9.0, `guard-86m` → 0.086.

    В `qwen/qwen3.5-9b` число `3.5` не помечено b/m и не считается. Если помеченных чисел
    несколько (`draft-0.5b-for-14b`), берётся наибольшее — консервативно для предела NFR-2.6."""
    hits = _SIZE_RE.findall(model_name.replace("_", "-").replace("/", "-"))
    if not hits:
        return None
    return max(float(num) / 1000.0 if unit.lower() == "m" else float(num) for num, unit in hits)


@dataclass(frozen=True)
class SizeVerdict:
    params_b: float
    status: str  # within_target | remote_verification | not_limited
    warning: str | None


def _validated_params(params_b: float | None, *, model: str, env_name: str) -> float:
    if params_b is None:
        raise ModelSizeError(
            f"размер модели {model!r} неизвестен: задайте {env_name} (NFR-2.6, fail-closed)"
        )
    if (
        isinstance(params_b, bool)
        or not isinstance(params_b, (int, float))
        or not math.isfinite(params_b)
        or params_b <= 0
    ):
        raise ModelSizeError(f"недопустимый размер модели: {params_b!r}")
    return float(params_b)


def check_model_size(
    params_b: float | None, *, model: str = "", env_name: str = DEFAULT_ENV
) -> SizeVerdict:
    """Предел NFR-2.6 для локальной модели: до 16B включительно, иначе отказ."""
    value = _validated_params(params_b, model=model, env_name=env_name)
    if value <= SIZE_TARGET_B:
        return SizeVerdict(value, "within_target", None)
    raise ModelSizeError(f"модель {model!r} {value:g}B больше предела {SIZE_TARGET_B:g}B (NFR-2.6)")


def resolve_params_b(
    params_b_raw: str | None, model: str | None, env_name: str = DEFAULT_ENV
) -> float | None:
    """Размер из явной переменной окружения, иначе из имени модели (issue #108)."""
    raw = (params_b_raw or "").strip()
    if raw:
        try:
            return float(raw)
        except ValueError:
            raise ModelSizeError(f"{env_name} не число") from None
    return parse_params_b(model or "")


def gate_endpoint(
    base_url: str | None,
    model: str | None,
    params_b_raw: str | None,
    env_name: str = DEFAULT_ENV,
    *,
    enforce_limit: bool = True,
) -> SizeVerdict | None:
    """Гейт NFR-2.6 для live-клиента (issue #108).

    - base_url не задан (тестовые заглушки complete, stub-режим) — проверять нечего: None;
    - не-локальный эндпоинт — remote-верификация, предел не применяется (инвариант 8c);
      известный размер помечается, неизвестный не гейтится (честный пин даёт launcher);
    - локальный эндпоинт — размер из явной переменной, иначе из имени модели;
      неизвестный размер — отказ (fail-closed); при `enforce_limit=False` размер
      всё равно обязателен, но предел 16B не применяется (атакующий).
    """
    if not (base_url or "").strip():
        return None
    if not is_local_url(base_url):
        try:
            params_b = resolve_params_b(params_b_raw, model, env_name)
        except ModelSizeError:
            params_b = None
        if params_b is None:
            return None
        return SizeVerdict(float(params_b), "remote_verification", None)
    params_b = resolve_params_b(params_b_raw, model, env_name)
    if not enforce_limit:
        value = _validated_params(params_b, model=model or "", env_name=env_name)
        return SizeVerdict(value, "not_limited", None)
    return check_model_size(params_b, model=model or "", env_name=env_name)
