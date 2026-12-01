## 1. Tasks

- [x] formulas `services/metrics/formulas.py` — L*, break-even, detection (формулы канона)
- [x] extract `services/metrics/extract.py` — извлечение эпизодов из сырой БД (read-only)
- [x] app `services/metrics/app.py` + `models.py` — /compute, /metrics/{config_name}, своё хранилище
- [x] tests `tests/test_metrics_golden.py` + `tests/test_metrics_service.py`
- [x] #82: DBAPI cursor/execute, закрытие курсора и фиксация SET для повторных транзакций
- [x] #82: SQLite read-only и PostgreSQL 18.7 (UTF-8), запрет INSERT после повторного checkout/rollback
- [x] #82: полный pytest (528 + 22 subtests), ruff изменённых файлов и openspec validate --all (46/46)
