## ADDED Requirements

### Requirement: Isolated copy roots SHALL be supported
The runner SHALL execute services and launcher from a per-stand git copy when
`--copies-root` is set.

#### Scenario: Copy preflight
- **WHEN** a copy HEAD differs from the main repository or tracked files are dirty
- **THEN** preflight fails before services start

#### Scenario: Per-copy launcher
- **WHEN** a stand runs a unit
- **THEN** uvicorn and `python -m launcher` use that stand's copy as cwd

### Requirement: Per-stand databases SHALL stay isolated
When per-stand DB URLs are set, the runner SHALL use one URL for both raw and
metrics of each stand and SHALL not create shared schemas.

#### Scenario: Per-stand env
- **WHEN** `LAB_STANDS_DB_URLS` or the template resolves one URL per stand
- **THEN** raw and metrics env of that stand are the same URL
- **AND** the merged target URL is not any stand URL

### Requirement: Phase plans SHALL run one phase at a time
The runner SHALL accept a phase file, assign unique run ids across phases, and
execute only the selected phase.

#### Scenario: Selected phase
- **WHEN** `--phases` has six phases and `--phase qwen3-8b-attack` is passed
- **THEN** only units of that phase are scheduled
- **AND** completed units of other phases are not started

#### Scenario: Repeated phase
- **WHEN** a phase is started again after its manifests exist
- **THEN** completed units are skipped by the existing resume check

### Requirement: Merge SHALL read every per-stand database
The merge SHALL verify the stored DB identities, read raw and finals from each
per-stand DB, and write merged raw and metrics to the configured merged DB.

#### Scenario: Wrong DB list
- **WHEN** the env DB list differs from `plan.json`
- **THEN** merge fails before writing

#### Scenario: Separate merged target
- **WHEN** all phase manifests and chains are complete
- **THEN** merged raw and metrics are written to `LAB_STANDS_MERGED_DB_URL`
