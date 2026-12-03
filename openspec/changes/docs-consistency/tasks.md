# Tasks

## 1. Tasks

- [x] docs Обновить lock-раздел в `services/shop/README.md`,
  `launcher/README.md` и `frozen/README.md` под fail-closed проверку #93
- [x] docs Исправить число сервисов smoke в `scripts/smoke.py` и
  `docs/agent-manual.md` — 6 (5 конвейера + UI)
- [x] docs Обновить docstring/комментарий `services/attack/episode.py`:
  stub — claim, live-LLM — сгенерированный opening с fallback на claim
- [x] spec Добавить дельту `specs/documentation-consistency/spec.md`

## 2. Validation

- [x] `git diff --check`
- [x] `ruff check` / `ruff format --check` (nixpkgs)
- [x] `uv run pytest` — 558 passed, 1 skipped, 22 subtests
- [x] `openspec validate --all` — 48 passed, 0 failed
