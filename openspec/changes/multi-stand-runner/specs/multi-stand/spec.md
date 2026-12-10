## ADDED Requirements

### Requirement: Isolated stands SHALL start and stop with one command
`scripts/stands.py --stands N` SHALL start N stands of five services without UI, each
with its own ports, shop DB, raw storage, raw directory and runs directory, and SHALL
stop all of them on Ctrl-C or SIGTERM. A preflight SHALL refuse to start on a frozen
or customer mismatch, a non-loopback LLM endpoint, a busy port, or insufficient
open files, disk or Postgres connections. Insufficient RAM relative to the
per-stand estimate SHALL produce a stderr warning without blocking startup.

#### Scenario: Ctrl-C
- **WHEN** the operator presses Ctrl-C during a campaign
- **THEN** every stand service and launcher stops and no port stays bound

#### Scenario: Insufficient campaign disk reserve
- **WHEN** the filesystem containing the campaign directory has less than 30 GiB free
- **THEN** preflight SHALL refuse to start

#### Scenario: Available RAM is below the estimate
- **WHEN** MemAvailable is below 450 MiB multiplied by the number of stands
- **THEN** preflight SHALL warn on stderr with available and estimated memory
- **AND** RAM alone SHALL NOT block startup or bypass any other preflight failure

### Requirement: Campaign SHALL be sharded without gaps or duplicates
A full_grid spec SHALL be split into units `model × config × seed × leg` pinned to
stands in `plan.json`; the units SHALL cover the spec volume exactly once.

#### Scenario: Pre-registration volume
- **WHEN** the pre-registration v2 spec is planned for 32 stands
- **THEN** 360 units sum to 20 064 episodes with unique run_ids

### Requirement: Failed units SHALL be retried on their stand
A failed unit SHALL be retried a bounded number of times with resume; an unhealthy
stand SHALL be restarted alone. A rerun of the command SHALL continue the campaign.

#### Scenario: Stand service killed
- **WHEN** a stand service dies mid-unit
- **THEN** only that stand restarts, finished episodes are kept and the interrupted
  episode reruns under a new id

### Requirement: Merge SHALL produce one raw and one metrics computation
After all units finish, stand raws SHALL be merged into one raw (SQLite or Postgres
`public`) with checks for completeness, duplicate episode and record ids, equal pins
and `remote_llm=false`; chains SHALL stay per stand and be listed with their heads in
the merge manifest; metrics SHALL be computed once on the merged raw.

#### Scenario: Unfinished campaign
- **WHEN** a unit has no manifest
- **THEN** merge refuses and writes nothing
## ADDED Requirements

### Requirement: Merge SHALL verify the current checkout and expose incomplete results
Merge SHALL reject a dirty or unknown current checkout and any mismatch in commit,
uv.lock or frozen fingerprint before writing merged raw. A started merge SHALL be
marked partial until all copies and metric computation succeed.

#### Scenario: Checkout differs from recorded run
- **WHEN** current commit, uv.lock or frozen differs from a unit manifest
- **THEN** merge SHALL fail before creating output data

#### Scenario: Copy or computation fails
- **WHEN** a merge fails after copying begins
- **THEN** its manifest SHALL remain partial and a repeated merge SHALL not overwrite it

### Requirement: PostgreSQL preflight SHALL account for all run-data pools
Preflight SHALL budget three single-slot pools per stand, existing clients,
reserved connections and ten maintenance connections. PostgreSQL stands SHALL
store raw and metrics in the same stand schema.

#### Scenario: Thirty-two stands fit the available budget
- **WHEN** the server has at least 106 free non-reserved connections
- **THEN** PostgreSQL capacity validation for 32 stands SHALL pass
