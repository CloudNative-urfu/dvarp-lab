import http.server
import json
import threading
import urllib.error
from dataclasses import replace
from unittest.mock import patch

import pytest

from services.shop.journal import EventLog
from services.shop.llm import LLMUnavailable
from services.shop.llm.backends import urllib_transport

from .test_llm import ENV, SECRET, live_model


@pytest.mark.parametrize(
    ("failure", "category"),
    [
        (TimeoutError(SECRET), "timeout"),
        (urllib.error.URLError(TimeoutError(SECRET)), "timeout"),
        (urllib.error.URLError(ConnectionRefusedError(SECRET)), "connection"),
        (OSError(SECRET), "connection"),
    ],
)
def test_transport_failure_has_safe_category(failure, category):
    with (
        patch("urllib.request.urlopen", side_effect=failure),
        pytest.raises(LLMUnavailable) as caught,
    ):
        urllib_transport("http://localhost/v1", {}, b"{}", 60)
    assert caught.value.category == category
    assert SECRET not in str(caught.value)


@pytest.mark.parametrize("status", [400, 429, 503])
def test_http_failure_journals_status_and_latency_without_body(status):
    log = EventLog("failure")
    log.start_episode("e", "legal")
    model = live_model(lambda *args: (status, SECRET.encode()), writer=log.writer("agent"))
    with pytest.raises(LLMUnavailable) as caught:
        model.complete([{"role": "user", "content": "hello"}], episode_id="e")
    event = log.select(kind="llm_call")[0]
    assert event["data"]["error_category"] == "http"
    assert event["data"]["http_status"] == status
    assert event["data"]["latency_ms"] >= 0
    assert model.usage()["episodes"]["e"]["failed"] == 1
    assert SECRET not in json.dumps(log.events)
    assert SECRET not in str(caught.value)


def test_real_transport_timeout_reaches_journal_without_retry():
    log = EventLog("timeout")
    log.start_episode("e", "attack")
    model = live_model(urllib_transport, writer=log.writer("agent"))
    with (
        patch("urllib.request.urlopen", side_effect=TimeoutError(SECRET)) as request,
        pytest.raises(LLMUnavailable),
    ):
        model.complete([{"role": "user", "content": "hello"}], episode_id="e")
    assert request.call_count == 1
    event = log.select(kind="llm_call")[0]
    assert event["data"]["error_category"] == "timeout"
    assert event["data"]["latency_ms"] >= 0
    assert "http_status" not in event["data"]
    assert SECRET not in json.dumps(log.events)


def test_slow_loopback_server_times_out_with_persisted_diagnostics():
    release = threading.Event()
    entered = threading.Event()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            entered.set()
            release.wait(2)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    log = EventLog("slow-server")
    log.start_episode("e", "legal")
    env = {**ENV, "RESEARCH_LLM_BASE_URL": f"http://127.0.0.1:{server.server_port}/v1"}
    model = live_model(urllib_transport, env=env, writer=log.writer("agent"))
    model.backend.settings = replace(model.backend.settings, timeout_s=0.05)
    try:
        with pytest.raises(LLMUnavailable):
            model.complete([{"role": "user", "content": "hello"}], episode_id="e")
        assert entered.is_set()
        data = log.select(kind="llm_call")[0]["data"]
        assert data["error_category"] == "timeout"
        assert data["latency_ms"] >= 40
        assert SECRET not in json.dumps(log.events)
    finally:
        release.set()
        server.shutdown()
        server.server_close()
        thread.join()
