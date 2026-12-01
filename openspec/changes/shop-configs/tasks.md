## 1. Tasks

- [x] registry `services/shop/configs/registry.py` — реестр конфигураций, fingerprint против lock (NFR-2.10, FR-1.14)
- [x] spec `services/shop/configs/spec.py` — спека конфигурации: гвардрейлы, политика, права, эскалация
- [x] build-demo `services/shop/configs/build.py`, `demo.py`, `process.py` — сборка, demo-линия, процесс (§9.2)
- [x] tests-configs `tests/test_configs.py` — полнота набора (NFR-2.12), заморозка, дрейф
- [x] lock-verify `lab/configlock.py` + `lab/nominal.check_config` — сверка SHA-256
  файла и содержания переданного объекта с `configs.lock.json` до применения
  (`shop /configure`, launcher), fail-closed без lock (issue #80, аудит I43-02);
  тесты расхождения и корректного конфига в `tests/test_nominal.py`
