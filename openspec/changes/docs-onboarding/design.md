# Design — docs-onboarding

## Структура

- `docs/` — человеко-читаемый вход: architecture, api, validity, pre-registration,
  plan, acceptance, backup, live-micro, economics, provenance.
- `docs/kb/` — agent-first: agent-manual, canon-drift-audit, lab-gap-review.
- `docs/diagrams/v3/` — текущие схемы; `docs/diagrams/legacy/` — старый scheme.svg.

`docs/README.md` и `docs/kb/README.md` задают два входа и ссылаются на общие
контракты.

## Ссылки

SVG переименованы в kebab-case; `architecture.md` обновлён. Ссылки внутри
перенесённых документов пересчитаны от нового расположения; цели проверены.
Активные ссылки в README/AGENTS/openspec/frozen/metrics обновлены. Исторические
openspec changes не трогаются.

## README

Добавлен короткий troubleshooting: порты, Python/NixOS, `LAB_RUNS_DIR`, smoke,
`--fresh`, `.env`, live/loopback, параллельные кампании. Без истории и
канцелярита.

## Приёмка

Чистый clone уже проверен на предыдущем срезе (`dev.py` health, smoke, pytest).
Для docs-only изменения повторный запуск не нужен; проверяются ссылки,
`openspec validate --all`, pytest и ruff.
