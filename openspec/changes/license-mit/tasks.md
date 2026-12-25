# Tasks

## Implementation

- [x] `LICENSE` (MIT, `Copyright (c) 2026 dvarp-lab contributors`).
- [x] `CONTRIBUTORS.md` с таблицей согласий (строки — по мере получения).
- [x] `pyproject.toml`: `license`, `license-files`, `authors`.
- [x] README: раздел «Лицензия».
- [x] issue #233: формула согласия и механика «комментарий + Approve».
- [ ] 4 комментария-согласия в #233: desmitry, sser1to, geekiot-hub,
      BruhWhyMeHaveNoIdea.
- [ ] 4 Approve на PR.
- [ ] Заполнить `CONTRIBUTORS.md` (имена, даты, ссылки), squash-merge.
- [ ] Закрыть и заблокировать #233.

## Validation

- [x] `openspec validate --all`
- [x] `git diff --check`
- [x] `uv run pytest -q` не требуется: только docs и метаданные.
