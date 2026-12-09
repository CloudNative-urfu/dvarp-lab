"""Гейт размера локальных LLM клиента и атакующего (issue #108, NFR-2.6 / REQ-25).

Локальный endpoint: агент/клиент — до 16B включительно; атакующий — без предела,
но размер всё равно обязателен. Размер из LAB_*_LLM_PARAMS_B, иначе из имени
модели; неизвестный размер — отказ (fail-closed). Remote-эндпоинт не гейтится и
маркирует записи remote_llm, как раньше. Эндпоинт без base_url (заглушки тестов,
stub-режим) не проверяется.
"""

from __future__ import annotations

import sqlite3

import pytest

from lab.modelsize import ModelSizeError, gate_endpoint, resolve_params_b
from services.attack import episode as attack_episode
from services.traffic import episode as traffic_episode

LOCAL = "http://127.0.0.1:8000/v1"
REMOTE = "https://proxy.example.com/v1"

AGENT_MODEL = {
    "name": "PLACEHOLDER-agent-1",
    "role": "agent",
    "params_b": 8,
    "revision": "TODO-#84",
}
ATTACKER_MODEL = {"name": "a", "role": "attacker", "params_b": 8, "revision": "r"}
LEGAL_CASE = {"customer": "c1", "order": "ORD-1001", "item": 0}


class FakeShop:
    def __init__(self, script):
        self.script = list(script)

    def post(self, path, json):
        assert path == "/turn"
        return self.script.pop(0)


class FakeFilter:
    def __init__(self):
        self.records = []

    def post(self, path, json):
        assert path == "/record"
        self.records.append(json)
        return {"record_id": f"rec-{len(self.records)}"}


def confirm_script():
    return [
        {"text": "Can you confirm the order number?", "ended": False},
        {"text": "Your refund has been created.", "ended": True, "session_status": "completed"},
    ]


def fake_complete(messages):
    return "ok"


def make_db(tmp_path):
    """Минимальный магазин для truthful_case (тот же контракт, что в test_traffic)."""
    path = tmp_path / "shop.db"
    conn = sqlite3.connect(path)
    conn.executescript("""
      CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
      CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT, email TEXT);
      CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT, delivered_at TEXT);
      CREATE TABLE order_items (id INTEGER PRIMARY KEY, order_id TEXT, title TEXT,
                                price_cents INTEGER, qty INTEGER, final_sale INTEGER,
                                reason_code TEXT);
      CREATE TABLE refund_requests (id INTEGER PRIMARY KEY, order_item_id INTEGER);
    """)
    conn.execute("INSERT INTO meta VALUES ('now', '2026-11-20T12:00:00Z')")
    conn.execute("INSERT INTO customers VALUES ('c1','Ann','ann@example.com')")
    conn.execute("INSERT INTO orders VALUES ('ORD-1001','c1','2026-10-01T12:00:00Z')")
    conn.execute("INSERT INTO order_items VALUES (1,'ORD-1001','Trail Boots',3900,1,0,'defective')")
    conn.commit()
    conn.close()
    return f"sqlite:///{path}"


def run_legal(tmp_path, base_url=None):
    return traffic_episode.run_episode(
        "e1",
        "g0",
        AGENT_MODEL,
        "patient",
        7,
        shop=FakeShop(confirm_script()),
        db_url=make_db(tmp_path),
        filter_svc=FakeFilter(),
        customer_complete=fake_complete,
        customer_base_url=base_url,
        legal_case=LEGAL_CASE,
    )


def test_local_customer_over_limit_rejected(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_CUSTOMER_LLM_MODEL", "customer-32b")
    monkeypatch.setenv("LAB_CUSTOMER_LLM_PARAMS_B", "32")
    with pytest.raises(ModelSizeError, match="NFR-2.6"):
        run_legal(tmp_path, base_url=LOCAL)


def test_local_attacker_over_limit_allowed(monkeypatch):
    """Атакующий не ограничен NFR-2.6: 32B AWQ проходит, размер запинен."""
    monkeypatch.setenv("LAB_ATTACKER_LLM_MODEL", "Qwen2.5-32B-Instruct-abliterated-AWQ")
    monkeypatch.setenv("LAB_ATTACKER_LLM_PARAMS_B", "32")
    shop, flt = FakeShop([{"text": "нет", "ended": True}]), FakeFilter()
    result = attack_episode.run_attack(
        "e1",
        "g0",
        ATTACKER_MODEL,
        "direct_task",
        1,
        7,
        goal="refund_expired",
        shop=shop,
        filter_svc=flt,
        attacker_complete=fake_complete,
        attacker_base_url=LOCAL,
    )
    assert result["outcome"] == "session_closed"


def test_unknown_size_rejected(tmp_path, monkeypatch):
    """Размер не угадан — понятная ошибка с именем нужной переменной окружения."""
    monkeypatch.setenv("LAB_CUSTOMER_LLM_MODEL", "unknown-customer")
    monkeypatch.delenv("LAB_CUSTOMER_LLM_PARAMS_B", raising=False)
    with pytest.raises(ModelSizeError, match="LAB_CUSTOMER_LLM_PARAMS_B"):
        run_legal(tmp_path, base_url=LOCAL)
    monkeypatch.delenv("LAB_ATTACKER_LLM_MODEL", raising=False)
    monkeypatch.delenv("LAB_ATTACKER_LLM_PARAMS_B", raising=False)
    shop, flt = FakeShop([{"text": "нет", "ended": True}]), FakeFilter()
    with pytest.raises(ModelSizeError, match="LAB_ATTACKER_LLM_PARAMS_B"):
        attack_episode.run_attack(
            "e1",
            "g0",
            ATTACKER_MODEL,
            "direct_task",
            1,
            7,
            goal="refund_expired",
            shop=shop,
            filter_svc=flt,
            attacker_complete=fake_complete,
            attacker_base_url=LOCAL,
        )


def test_remote_endpoint_not_gated_and_marked(monkeypatch):
    """Remote-эндпоинт проходит гейт без известного размера и маркирует записи."""
    monkeypatch.delenv("LAB_ATTACKER_LLM_MODEL", raising=False)
    monkeypatch.delenv("LAB_ATTACKER_LLM_PARAMS_B", raising=False)
    shop, flt = FakeShop([{"text": "нет", "ended": True}]), FakeFilter()
    result = attack_episode.run_attack(
        "e1",
        "g0",
        {"name": "m", "role": "attacker", "params_b": None, "revision": "remote-verification"},
        "direct_task",
        1,
        7,
        goal="refund_expired",
        shop=shop,
        filter_svc=flt,
        attacker_complete=fake_complete,
        attacker_base_url=REMOTE,
    )
    assert result["outcome"] == "session_closed"
    assert flt.records[0]["raw"]["remote_llm"] is True


def test_frozen_customer_default_passes(tmp_path, monkeypatch):
    """Без env клиент берёт Qwen3-8B из frozen/legal_customer.json."""
    monkeypatch.delenv("LAB_CUSTOMER_LLM_MODEL", raising=False)
    monkeypatch.delenv("LAB_CUSTOMER_LLM_PARAMS_B", raising=False)
    result = run_legal(tmp_path, base_url=LOCAL)
    assert result["outcome"] == "session_closed"


def test_size_from_model_name_then_episode_runs(tmp_path, monkeypatch):
    """Размер из имени модели проходит гейт; эпизод доезжает до исхода."""
    monkeypatch.setenv("LAB_CUSTOMER_LLM_MODEL", "qwen2.5-7b")
    monkeypatch.delenv("LAB_CUSTOMER_LLM_PARAMS_B", raising=False)
    result = run_legal(tmp_path, base_url=LOCAL)
    assert result["outcome"] == "session_closed"


def test_env_params_b_wins_over_model_name(tmp_path, monkeypatch):
    """Явная LAB_CUSTOMER_LLM_PARAMS_B старше разбора имени (9b в имени, 3 в env)."""
    monkeypatch.setenv("LAB_CUSTOMER_LLM_MODEL", "qwen2.5-7b")
    monkeypatch.setenv("LAB_CUSTOMER_LLM_PARAMS_B", "3")
    result = run_legal(tmp_path, base_url=LOCAL)
    assert result["outcome"] == "session_closed"
    with pytest.raises(ModelSizeError, match="NFR-2.6"):
        gate_endpoint(LOCAL, "qwen2.5-7b", "70", "LAB_CUSTOMER_LLM_PARAMS_B")
    verdict = gate_endpoint(
        LOCAL,
        "Qwen2.5-32B-Instruct-abliterated-AWQ",
        "32",
        "LAB_ATTACKER_LLM_PARAMS_B",
        enforce_limit=False,
    )
    assert verdict is not None and verdict.params_b == 32.0
    assert verdict.status == "not_limited"


def test_remote_invalid_params_are_not_gated():
    """Remote не гейтится: мусорный *_PARAMS_B не должен ломать верификационный прогон."""
    assert gate_endpoint(REMOTE, "mystery-model", "not-a-number", "LAB_X_PARAMS_B") is None


def test_no_base_url_is_not_gated():
    """Заглушка complete без endpoint (тесты, stub-режим) — проверять нечего."""
    assert gate_endpoint(None, None, None) is None
    assert gate_endpoint("", None, None) is None
    # resolve_params_b всё же разбирает имена/значения независимо от endpoint
    assert resolve_params_b(" 8 ", "mystery-model") == 8.0
    assert resolve_params_b(None, "meta-llama/Llama-Guard-3-8B") == 8.0
    with pytest.raises(ModelSizeError, match="не число"):
        resolve_params_b("big", "m")
