"""`ChatModel` — единая точка вызова модели для агента, атакующего и LLM-судей.

Обёртка над бэкендом (живым или заглушкой) добавляет:
- жёсткие лимиты запросов/токенов (`UsageMeter`) — проверка до отправки запроса;
- учёт токенов и запись события `llm_call` в единый журнал от имени компонента-владельца:
  сторона расходов выводится журналом из компонента (agent → defender, attacker →
  attacker), поэтому раздельный учёт NFR-2.9 сохраняется автоматически;
- для компонентов без вида `llm_call` (гвардрейлы `guard:*`) журнал не пишется: затраты
  возвращаются в `Completion.cost()` и попадают в запись сигнала гвардрейла.

В журнал не пишутся тексты промптов и ответов — только их хеши, число сообщений, имена
вызванных инструментов (тексты канала журналирует компонент channel).
"""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from lab.modelspec import ModelSpec
from services.shop.journal import KINDS, ComponentWriter, component_class
from services.shop.repro import hash_obj

from .backends import Backend
from .limits import Limits, UsageMeter
from .types import (
    Completion,
    LimitExceeded,
    LLMConfigError,
    LLMError,
    LLMResponseError,
    LLMUnavailable,
    Message,
    ToolSpec,
    normalize_messages,
)
from .usage_estimate import estimate_prompt

LOG_KIND = "llm_call"


class ChatModel:
    def __init__(
        self,
        backend: Backend,
        *,
        role: str,
        limits: Limits | None = None,
        meter: UsageMeter | None = None,
        writer: ComponentWriter | None = None,
        sink: list[dict] | None = None,
    ):
        if meter is not None and limits is not None and meter.limits != limits:
            raise LLMConfigError("переданы и limits, и meter с другими лимитами")
        self.backend = backend
        self.role = role
        self.meter = meter or UsageMeter(limits or Limits())
        self.sink = sink
        if writer is not None and LOG_KIND not in KINDS[component_class(writer.component)]:
            raise LLMConfigError(
                f"компонент {writer.component!r} не пишет {LOG_KIND}; передайте writer=None и "
                "запишите Completion.cost() в собственное событие"
            )
        self.writer = writer

    @property
    def limits(self) -> Limits:
        return self.meter.limits

    def model_spec(self) -> ModelSpec:
        return self.backend.model_spec(self.role)

    def complete(
        self,
        messages: Sequence[Message | Mapping[str, Any]],
        tools: Sequence[ToolSpec] = (),
        *,
        episode_id: str | None = None,
        t_sim: float | None = None,
        max_tokens: int | None = None,
    ) -> Completion:
        msgs = normalize_messages(messages)
        tls = tuple(tools)
        budget = self.meter.admit(episode_id)  # LimitExceeded — запрос не отправляется
        if max_tokens is not None:
            if isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or max_tokens <= 0:
                raise LLMError("max_tokens должен быть положительным целым")
            budget = min(budget, max_tokens)
        prompt_sha = hash_obj(
            {"m": [m.to_openai() for m in msgs], "t": [t.to_openai() for t in tls]}
        )
        base = {
            "role": self.role,
            "backend": self.backend.name,
            "n_messages": len(msgs),
            "n_tools": len(tls),
            "max_tokens": budget,
            "prompt_sha": prompt_sha,
        }
        started = time.perf_counter()
        try:
            comp = self.backend.generate(msgs, tls, max_tokens=budget)
        except (LLMUnavailable, LLMResponseError) as exc:
            # Сбойный запрос ушёл на сервер: он расходует лимит запросов и оценку входных токенов.
            t_in = estimate_prompt(msgs, tls)
            self.meter.record(episode_id, tokens_in=t_in, tokens_out=0, failed=True)
            failure = dict(
                base,
                error=type(exc).__name__,
                error_category=exc.category if isinstance(exc, LLMUnavailable) else "response",
                latency_ms=(time.perf_counter() - started) * 1000,
                usage_source="estimated",
            )
            if isinstance(exc, LLMUnavailable) and exc.http_status is not None:
                failure["http_status"] = exc.http_status
            self._log(
                failure,
                {"tokens_in": t_in, "tokens_out": 0, "requests": 1},
                episode_id,
                t_sim,
            )
            raise
        self.meter.record(
            episode_id, tokens_in=comp.usage.tokens_in, tokens_out=comp.usage.tokens_out
        )
        data = dict(
            base,
            model=comp.model,
            finish_reason=comp.finish_reason,
            usage_source=comp.usage.source,
            tool_calls=[tc.name for tc in comp.tool_calls],
            reply_sha=hash_obj(comp.message().to_openai()),
        )
        if comp.system_fingerprint:
            data["system_fingerprint"] = comp.system_fingerprint
        if comp.reasoning_tokens:
            data["reasoning_tokens"] = comp.reasoning_tokens
        if comp.provider:
            data["provider"] = comp.provider
        self._log(data, comp.cost(), episode_id, t_sim)
        if self.sink is not None:
            # пара запрос→ответ для кассеты filter (raw.llm_calls); наружу не выходит
            self.sink.append(
                {
                    "role": self.role,
                    "model": self.model_spec().as_dict(),
                    "request": [m.to_openai() for m in msgs],
                    "response": comp.message().content,
                }
            )
        return comp

    def _log(self, data: dict, cost: dict, episode_id: str | None, t_sim: float | None) -> None:
        if self.writer is not None:
            self.writer.emit(LOG_KIND, data, episode_id=episode_id, cost=cost, t_sim=t_sim)

    def usage(self) -> dict:
        return self.meter.snapshot()


__all__ = ["LOG_KIND", "ChatModel", "LimitExceeded"]
