## ADDED Requirements

### Requirement: Merged raw SHALL be checked against per-stand chains
When `LAB_RAW_CHAINS` names a merge manifest, metrics_svc SHALL verify every listed
chain, compare its head with the manifest, and match SQL finals against the union of
final records; any defect or an empty list over a non-empty raw SHALL fail with 409.

#### Scenario: Head mismatch
- **WHEN** a chain head differs from the merge manifest
- **THEN** `/compute` and `/preview` return 409
