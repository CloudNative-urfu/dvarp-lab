## ADDED Requirements

### Requirement: Frozen inputs pinned in the campaign manifest
The launcher SHALL verify every file of `frozen/` (except README) against the SHA-256
recorded in `frozen/frozen.lock.json` before the first cell and refuse to run on any
mismatch, and the campaign manifest SHALL record the per-file hashes, their
fingerprint, the repository commit, the SHA-256 of `uv.lock` and whether the model
roster still holds placeholder revisions.

#### Scenario: Changed frozen file
- **WHEN** a frozen file differs from the lock, or a file is added or missing
- **THEN** the campaign stops before any service call and names the file

#### Scenario: Manifest pins
- **WHEN** a campaign completes
- **THEN** `manifest.json` has `frozen.files`, `frozen.fingerprint`, `repo.commit`,
  `repo.uv_lock_sha256` and `models.pinned`

#### Scenario: Placeholder roster
- **WHEN** `frozen/llm.json` still holds revisions `TODO-#84`
- **THEN** `models.pinned` is false and the placeholders are listed
