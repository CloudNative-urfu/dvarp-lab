## ADDED Requirements

### Requirement: Finalize appends final payload to chain
filter_svc SHALL append a canonical `episode_final` payload to `chain.jsonl` on
every successful `/finalize` call. The payload SHALL include the episode key,
model spec, verdict, guard signals, leak fields, run/seed and remote/attacker
fields used by metrics.

#### Scenario: Final is chain-confirmed
- **WHEN** `/finalize` succeeds
- **THEN** `chain.jsonl` contains an `episode_final` payload with the same key
  and fields as the SQL `episode_finals` row
