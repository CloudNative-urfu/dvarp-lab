## ADDED Requirements

### Requirement: Remote endpoint ignores invalid size params
`gate_endpoint` SHALL NOT fail a non-local endpoint because of an invalid
`*_PARAMS_B` value; remote verification remains outside the NFR-2.6 local size
gate. A known valid size MAY still be marked as `remote_verification`.

#### Scenario: Remote with malformed params
- **WHEN** the endpoint is non-local and `*_PARAMS_B` is not a number
- **THEN** the gate returns no verdict and the remote run continues with its
  existing `remote_llm` marking
