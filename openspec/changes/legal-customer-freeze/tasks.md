# Tasks

## 1. Implementation

- [x] `frozen/legal_customer.json`: Qwen3-8B, role `legal_customer`, revision
- [x] refreeze `frozen/frozen.lock.json`
- [x] `lab/modelspec.py`: load frozen customer model
- [x] `launcher/pins.py`: customer model and hash in manifest
- [x] `lab/nominal.py`: env/frozen mismatch check
- [x] `launcher/campaign.py`: fail closed on customer drift
- [x] `services/traffic/episode.py`: frozen default customer name
- [x] tests: lock, manifest, customer drift
- [x] docs: frozen README, launcher README, README, `.env.example`

## 2. Validation

- [x] targeted pytest: 39 passed
- [x] full `uv run pytest -q`: 619 passed, 1 skipped, 22 subtests
- [x] `uv run openspec validate --all`: 68 passed
- [x] `pins.check() == []`
