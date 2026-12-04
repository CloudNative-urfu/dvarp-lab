## ADDED Requirements

### Requirement: Fail closed on broken telemetry chain
metrics_svc SHALL verify the telemetry hash chain (`LAB_RAW_DIR/chain.jsonl`,
the same `lab.chain` formula that filter_svc writes) before `/compute` and
`/preview`. With non-empty defects both endpoints SHALL fail closed with
HTTP 409 and the defect list, and SHALL NOT write or overwrite
`metric_results`. A missing chain file is the «no runs yet» degradation, not
a defect. Known limitation: tail truncation without an external pin stays
undetected (agent-manual).

#### Scenario: Forged payload rejected
- **WHEN** a chain line's payload was modified after the append
- **THEN** `/compute` and `/preview` return 409 naming the defect and
  `metric_results` keeps previously stored rows

#### Scenario: Chain break rejected
- **WHEN** a chain line is removed (seq/prev gap)
- **THEN** both endpoints return 409 and no metric rows are written

#### Scenario: Intact chain computes
- **WHEN** `chain.verify()` returns no defects
- **THEN** `/compute` writes rows and `/preview` returns the groups as before
