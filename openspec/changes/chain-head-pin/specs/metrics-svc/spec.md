## ADDED Requirements

### Requirement: Optional external chain head pin
metrics_svc SHALL support `LAB_CHAIN_PIN` as a literal chain head hash or a path
to a file containing it. When set, `/compute` and `/preview` SHALL fail closed
with HTTP 409 if the current `chain.jsonl` head differs from the pin. When unset,
the documented tail-truncation limitation remains.

#### Scenario: Tail truncation with pin
- **WHEN** `LAB_CHAIN_PIN` matches the original head and the chain tail is truncated
- **THEN** both endpoints return 409 and no metric rows are written

#### Scenario: No pin
- **WHEN** `LAB_CHAIN_PIN` is unset and the chain tail is truncated
- **THEN** the documented limitation remains; other chain/final checks still apply
