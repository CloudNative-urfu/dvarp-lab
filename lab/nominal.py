"""Номинальная проверка конфигурации перед каждым прогоном и маркировка remote-эндпоинтов.

Локальность LLM-эндпоинтов не гейт: любой http(s) base_url допускается, а
не-локальный автоматически включает тройной guard remote-прогона (инвариант 8c).
Ростер моделей — справочник заморозки, тоже не гейт.
Конфигурация — гейт: она сверяется с замороженным lock (lab.configlock, NFR-2.10).
"""

from __future__ import annotations

import ipaddress
import os
from collections.abc import Mapping
from urllib.parse import urlsplit

from lab.configlock import check_lock
from lab.modelspec import FROZEN_DIR, ModelSpec, load_legal_customer

# base_url живых клиентов: агент shop_svc, легальный клиент traffic_svc, атакующий attack_svc
LLM_BASE_URL_ENV = (
    "RESEARCH_LLM_BASE_URL",
    "LAB_CUSTOMER_LLM_BASE_URL",
    "LAB_ATTACKER_LLM_BASE_URL",
    "LAB_GUARD_LLM_BASE_URL",
)


def is_local_url(url: str) -> bool:
    """Локальный контур = loopback (127.0.0.0/8, ::1, localhost); всё прочее — remote."""
    host = (urlsplit(url.strip()).hostname or "").lower()
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def remote_endpoints(environ: Mapping[str, str] | None = None) -> list[str]:
    """Заданные в env не-локальные base_url живых клиентов (только имена переменных)."""
    env = os.environ if environ is None else environ
    return [
        key
        for key in LLM_BASE_URL_ENV
        if (env.get(key) or "").strip() and not is_local_url(env[key])
    ]


def check_customer_model(environ: Mapping[str, str] | None = None) -> list[str]:
    """Env customer-модель не должна расходиться с frozen/legal_customer.json.

    Для не-локального endpoint это remote-верификация (инвариант 8c): имя вне
    frozen допускается, пин получает remote-verification. Локальный контур
    по-прежнему требует точного frozen-имени.
    """
    env = os.environ if environ is None else environ
    base = (env.get("LAB_CUSTOMER_LLM_BASE_URL") or "").strip()
    if base and not is_local_url(base):
        return []
    requested = (env.get("LAB_CUSTOMER_LLM_MODEL") or "").strip()
    if not requested:
        return []
    frozen = load_legal_customer()
    if requested != frozen.name:
        return [
            (
                f"LAB_CUSTOMER_LLM_MODEL={requested!r} не совпадает с "
                f"frozen/legal_customer.json {frozen.name!r}"
            )
        ]
    requested_b = (env.get("LAB_CUSTOMER_LLM_PARAMS_B") or "").strip()
    if requested_b:
        try:
            params_b = float(requested_b)
        except ValueError:
            return [f"LAB_CUSTOMER_LLM_PARAMS_B={requested_b!r} не число"]
        if params_b != frozen.params_b:
            return [
                (
                    f"LAB_CUSTOMER_LLM_PARAMS_B={params_b!r} не совпадает с "
                    f"frozen/legal_customer.json {frozen.params_b!r}"
                )
            ]
    return []


def check_config(
    config_name: str,
    config: dict,
    agents: list[ModelSpec],
    allow_remote: bool = False,
) -> list[str]:
    """Возвращает список замечаний; пустой список — прогон можно запускать.

    Конфигурация сверяется с замороженным lock (`configs/configs.lock.json`):
    файл — по SHA-256 записи lock, переданный объект — с замороженным файлом;
    без lock fail-closed. allow_remote и agents приняты для совместимости и
    не гейтят (remote маркируется, а не запрещается).
    """
    return check_lock(config_name, config, FROZEN_DIR / "configs")
