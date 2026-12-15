## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/193

Документация смешана: SVG в корне `docs/`, human- и agent-документы не разделены,
а README не покрывает типовые сбои запуска. Нужен человеко-читаемый корень,
agent-first `docs/kb/` и отдельная папка схем.

## What Changes

- SVG → `docs/diagrams/v3/` (kebab-case) и `docs/diagrams/legacy/scheme.svg`.
- `docs/agent-manual.md`, `docs/canon-drift-audit.md`, `docs/lab-gap-review.md`
  → `docs/kb/`.
- Новые `docs/README.md` и `docs/kb/README.md`.
- Обновлены активные ссылки в README, AGENTS, openspec/config, frozen/metrics README,
  architecture и внутри перенесённых документов.
- README: раздел «Если запуск не идёт».
- Исторические openspec changes не переписываются.

## Capabilities

### New Capabilities
- `docs-onboarding`: структура human/kb docs, схемы и troubleshooting запуска.

### Modified Capabilities
<!-- none -->

## Impact

Только структура и ссылки документации. Код, frozen и данные прогонов не меняются.
