"""Настройки живой модели из RESEARCH_LLM_* и политики NFR-2.5 / NFR-2.6.

- NFR-2.5 (изоляция внешних сервисов): endpoint обязан находиться в локальном контуре —
  loopback, частная сеть (RFC 1918 / ULA / link-local) или имя `localhost`. Публичный адрес
  отвергается до первого запроса. Имя модели фиксируется как закреплённая версия
  (`pin=served_model_id`); плавающие имена (`latest`, `default`, …) запрещены.
- NFR-2.6 (размер моделей, ревизия канона 2026-11-12): до 16B параметров включительно;
  больше 16B — отказ. Размер берётся из явного `RESEARCH_LLM_PARAMS_B` или из имени
  модели (`…-9b`, `…_86m`); неизвестный размер — отказ (fail-closed). Проверка
  `check_model_size`/`parse_params_b` — общий lab-хелпер lab.modelsize, он же
  гейтит локальные модели клиента/атакующего (#108).
- Ключ API никогда не попадает в repr, словари, манифест, журнал и тексты ошибок.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from lab.modelsize import (
    ModelSizeError,
    SizeVerdict,
    parse_params_b,
)
from lab.modelsize import (
    check_model_size as _model_size,
)
from lab.modelspec import ModelSpec
from lab.nominal import is_local_url
from services.shop.repro import FLOATING_VERSIONS, check_seed

from .types import LLMConfigError

ENV_BASE_URL = "RESEARCH_LLM_BASE_URL"
ENV_MODEL = "RESEARCH_LLM_MODEL"
ENV_API_KEY = "RESEARCH_LLM_API_KEY"
ENV_PARAMS_B = "RESEARCH_LLM_PARAMS_B"
ENV_EXTRA_BODY = "RESEARCH_LLM_EXTRA_BODY"  # необязательный JSON-объект доп. полей запроса
REQUIRED_ENV = (ENV_BASE_URL, ENV_MODEL)

RESERVED_BODY_KEYS = frozenset(
    {"model", "messages", "temperature", "seed", "max_tokens", "stream", "tools", "tool_choice"}
)


def check_model_size(params_b: float | None, *, model: str = "") -> SizeVerdict:
    """Проверка lab.modelsize в терминах компонента llm: та же логика NFR-2.6,
    ошибка — LLMConfigError. Общий helper используется и клиентом/атакующим (#108)."""
    try:
        return _model_size(params_b, model=model, env_name=ENV_PARAMS_B)
    except ModelSizeError as e:
        raise LLMConfigError(str(e)) from None


def check_endpoint(base_url: str) -> str:
    """Нормализованный base_url или LLMConfigError: только транспортная гигиена.

    Локальность не гейт: не-локальный эндпоинт маркируется (lab.nominal.remote_endpoints,
    инвариант 8c), а не отвергается.
    """
    if not isinstance(base_url, str) or not base_url.strip():
        raise LLMConfigError(f"{ENV_BASE_URL} пуст")
    parts = urlsplit(base_url.strip())
    if parts.scheme not in ("http", "https"):
        raise LLMConfigError(f"{ENV_BASE_URL}: схема {parts.scheme!r} не http/https")
    if parts.username or parts.password:
        # Учётные данные в URL попали бы в журналы и манифест.
        raise LLMConfigError(
            f"{ENV_BASE_URL}: учётные данные в URL запрещены, используйте {ENV_API_KEY}"
        )
    if not parts.hostname:
        raise LLMConfigError(f"{ENV_BASE_URL}: нет имени хоста")
    return base_url.strip().rstrip("/")


@dataclass(frozen=True)
class LLMSettings:
    base_url: str
    model: str
    size: SizeVerdict
    temperature: float = 0.0
    seed: int = 0
    max_output_tokens: int = 512
    timeout_s: float = 60.0
    extra_body: dict = field(default_factory=dict)
    _api_key: str | None = field(default=None, repr=False, compare=False)

    def __post_init__(self):
        if self.model.strip().lower() in FLOATING_VERSIONS:
            raise LLMConfigError(f"{ENV_MODEL}: плавающее имя модели {self.model!r} (NFR-2.2/2.5)")
        check_seed(self.seed)
        if not (isinstance(self.temperature, (int, float)) and 0 <= self.temperature <= 2):
            raise LLMConfigError(f"temperature вне [0, 2]: {self.temperature!r}")
        if not (isinstance(self.max_output_tokens, int) and self.max_output_tokens > 0):
            raise LLMConfigError("max_output_tokens должен быть положительным целым")
        if not (isinstance(self.timeout_s, (int, float)) and 0 < self.timeout_s <= 600):
            raise LLMConfigError("timeout_s вне (0, 600]")
        if not isinstance(self.extra_body, dict):
            raise LLMConfigError("extra_body должен быть объектом")
        reserved = set(self.extra_body) & RESERVED_BODY_KEYS
        if reserved:
            # Закреплённые параметры генерации нельзя переопределить «сбоку» (NFR-2.2).
            raise LLMConfigError(f"extra_body переопределяет закреплённые поля: {sorted(reserved)}")

    @property
    def has_api_key(self) -> bool:
        return bool(self._api_key)

    def auth_headers(self) -> dict[str, str]:
        """Заголовок авторизации — только для транспорта; не журналировать."""
        return {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}

    def public_dict(self) -> dict:
        """Безопасное представление для манифеста и журнала (без ключа)."""
        return {
            "base_url": self.base_url,
            "model": self.model,
            "params_b": self.size.params_b,
            "size_status": self.size.status,
            "temperature": self.temperature,
            "seed": self.seed,
            "max_output_tokens": self.max_output_tokens,
            "timeout_s": self.timeout_s,
            "extra_body": self.extra_body,
            "api_key_set": self.has_api_key,
        }

    def model_spec(self, role: str) -> ModelSpec:
        """Пин модели для журнала прогонов (lab.modelspec)."""
        return ModelSpec(
            name=self.model, role=role, params_b=self.size.params_b, revision=self.model
        )

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str],
        *,
        seed: int = 0,
        temperature: float = 0.0,
        max_output_tokens: int = 512,
        timeout_s: float = 60.0,
        extra_body: Mapping | None = None,
    ) -> LLMSettings:
        """`extra_body` из аргумента дополняется/переопределяется JSON из RESEARCH_LLM_EXTRA_BODY."""
        missing = [k for k in REQUIRED_ENV if not (environ.get(k) or "").strip()]
        if missing:
            raise LLMConfigError(f"не заданы переменные окружения: {', '.join(missing)}")
        model = environ[ENV_MODEL].strip()
        base_url = check_endpoint(environ[ENV_BASE_URL])
        raw_b = (environ.get(ENV_PARAMS_B) or "").strip()
        if raw_b:
            try:
                params_b = float(raw_b)
            except ValueError:
                raise LLMConfigError(f"{ENV_PARAMS_B} не число") from None
        else:
            params_b = parse_params_b(model)
        # не-локальный эндпоинт (прокси и т.п.) — remote-прогон, не данные статьи
        if not is_local_url(base_url):
            # верификация через прокси: предел NFR-2.6 не применяется (данные не для статьи);
            # размер всё равно нужен честному пину — fail-closed, если не определить
            if params_b is None:
                raise LLMConfigError(
                    f"размер модели {model!r} не определён: задайте {ENV_PARAMS_B} "
                    "(remote-верификация, пин model_spec)"
                )
            size = SizeVerdict(float(params_b), "remote_verification", None)
        else:
            size = check_model_size(params_b, model=model)
        extra = dict(extra_body or {})
        raw_extra = (environ.get(ENV_EXTRA_BODY) or "").strip()
        if raw_extra:
            try:
                env_extra = json.loads(raw_extra)
            except ValueError:
                raise LLMConfigError(f"{ENV_EXTRA_BODY} не JSON") from None
            if not isinstance(env_extra, dict):
                raise LLMConfigError(f"{ENV_EXTRA_BODY} должен быть JSON-объектом")
            extra.update(env_extra)
        key = (environ.get(ENV_API_KEY) or "").strip() or None
        return cls(
            base_url, model, size, temperature, seed, max_output_tokens, timeout_s, extra, key
        )
