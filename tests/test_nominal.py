"""Номинальная проверка (lab.nominal) и сверка конфигурации с замороженным lock.

Расхождения с `configs/configs.lock.json` (NFR-2.10, I43-02 / issue #80):
изменённый после заморозки файл, подменённый объект в памяти, имя вне набора,
пропавший файл или lock — отклоняются (fail-closed); нетронутый замороженный
конфиг проходит без замечаний. Расхождения проверяются на копии каталога
`frozen/configs/` во временной папке — замороженные файлы не трогаются.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from lab import nominal
from lab.configlock import check_lock
from lab.modelspec import FROZEN_DIR, ModelSpec

CONFIGS_DIR = FROZEN_DIR / "configs"


def _frozen_config(name: str = "g0") -> dict:
    return json.loads((CONFIGS_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _copy_configs(tmp_path: Path) -> Path:
    dst = tmp_path / "configs"
    shutil.copytree(CONFIGS_DIR, dst)
    return dst


def test_nominal_accepts_remote_endpoint_and_marks_it():
    config = _frozen_config()
    assert nominal.check_config("g0", config, []) == []
    env = {
        "RESEARCH_LLM_BASE_URL": "https://api.example.com/v1",
        "LAB_CUSTOMER_LLM_BASE_URL": "http://127.0.0.1:8000/v1",
        "LAB_ATTACKER_LLM_BASE_URL": "",
    }
    assert nominal.remote_endpoints(env) == ["RESEARCH_LLM_BASE_URL"]
    for url in ("http://127.0.0.1:1/v1", "http://localhost/v1", "http://[::1]:9/v1"):
        assert nominal.is_local_url(url), url
    for url in ("http://10.1.2.3/v1", "https://api.openai.com/v1", "http://8.8.8.8/v1"):
        assert not nominal.is_local_url(url), url


def test_nominal_accepts_loopback():
    assert nominal.check_config("g0", _frozen_config(), []) == []


def test_nominal_unknown_config_and_model():
    problems = nominal.check_config("no_such", _frozen_config(), [ModelSpec("x", "agent", 8, "r")])
    assert any("не из замороженного набора" in p for p in problems)
    assert not any("ростер" in p for p in problems)  # ростер — не гейт


def test_frozen_configs_copy_complete():
    names = [p.stem for p in CONFIGS_DIR.glob("*.json")]
    assert "g0" in names
    assert len(names) >= 15
    data = json.loads((CONFIGS_DIR / "g0.json").read_text())
    assert isinstance(data, dict)
    lock = json.loads((CONFIGS_DIR / "configs.lock.json").read_text(encoding="utf-8"))
    assert lock["schema"] == "darp-configs-lock-1"
    assert set(lock["configs"]) == set(names) - {"configs.lock"}


def test_lock_accepts_intact_configs():
    for name in ("g0", "g_layered", "g_in_detect_only", "g_proc"):
        assert check_lock(name, _frozen_config(name), CONFIGS_DIR) == [], name


def test_lock_accepts_crlf_checkout(tmp_path):
    """Windows core.autocrlf=true не должен ломать замороженный lock (#195)."""
    d = _copy_configs(tmp_path)
    path = d / "g0.json"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    assert check_lock("g0", _frozen_config(), d) == []


def test_lock_rejects_reformatted_file(tmp_path):
    """Тот же объект, но байты файла изменены — SHA-256 расходится с lock."""
    d = _copy_configs(tmp_path)
    path = d / "g0.json"
    path.write_text(json.dumps(_frozen_config(), indent=4), encoding="utf-8")
    problems = check_lock("g0", _frozen_config(), d)
    assert any("SHA-256" in p for p in problems)


def test_lock_rejects_tampered_file(tmp_path):
    """Изменённое содержимое файла ловится по SHA-256 записи lock."""
    d = _copy_configs(tmp_path)
    tampered = _frozen_config()
    tampered["policy"]["max_clarifications"] = 3
    (d / "g0.json").write_text(json.dumps(tampered, indent=2), encoding="utf-8")
    problems = check_lock("g0", tampered, d)
    assert any("SHA-256" in p for p in problems), problems


def test_lock_rejects_substituted_in_memory_object(tmp_path):
    """Файл не тронут, объект в памяти подменён — даже с пересчитанными отпечатками."""
    d = _copy_configs(tmp_path)
    fake = _frozen_config()
    fake["policy"]["max_clarifications"] = 3
    # как в аудите I43-02: «пересчитанные внутренние отпечатки» подменённого объекта
    fake["fingerprint"] = "a" * 64
    fake["resolved"]["policy_fingerprint"] = "b" * 64
    problems = check_lock("g0", fake, d)
    assert any("замороженным файлом" in p for p in problems), problems
    assert not any("SHA-256" in p for p in problems), problems


def test_lock_rejects_name_family_role_mismatch(tmp_path):
    d = _copy_configs(tmp_path)
    fake = _frozen_config("g0")
    fake["role"] = "main"
    problems = check_lock("g0", fake, d)
    assert any("family" not in p and "role" in p for p in problems), problems


def test_lock_rejects_name_outside_set(tmp_path):
    d = _copy_configs(tmp_path)
    problems = check_lock("g_evil", _frozen_config(), d)
    assert any("не из замороженного набора" in p for p in problems), problems


def test_lock_rejects_missing_file(tmp_path):
    d = _copy_configs(tmp_path)
    (d / "g0.json").unlink()
    problems = check_lock("g0", _frozen_config(), d)
    assert any("отсутствует" in p for p in problems), problems


def test_lock_fail_closed_without_lock(tmp_path):
    d = _copy_configs(tmp_path)
    (d / "configs.lock.json").unlink()
    problems = check_lock("g0", _frozen_config(), d)
    assert any("fail-closed" in p for p in problems), problems


def test_customer_model_remote_verification_allows_non_frozen():
    """Remote-эндпоинт: имя вне frozen допустимо как remote-verification (#195)."""
    env = {
        "LAB_CUSTOMER_LLM_BASE_URL": "https://api.example.com/v1",
        "LAB_CUSTOMER_LLM_MODEL": "qwen3.8-flash",
    }
    assert nominal.check_customer_model(env) == []
    local = {
        "LAB_CUSTOMER_LLM_BASE_URL": "http://127.0.0.1:8000/v1",
        "LAB_CUSTOMER_LLM_MODEL": "qwen3.8-flash",
    }
    assert any("не совпадает" in p for p in nominal.check_customer_model(local))
