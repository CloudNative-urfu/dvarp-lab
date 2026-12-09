## ADDED Requirements

### Requirement: Legal customer model SHALL be frozen and pinned
The launcher SHALL pin the legal customer model from
`frozen/legal_customer.json`, record its SHA-256 and spec in the campaign
manifest, and refuse to start when the environment disagrees with the frozen
model.

#### Scenario: Frozen default
- **WHEN** `LAB_CUSTOMER_LLM_MODEL` is unset
- **THEN** traffic uses the model name from `frozen/legal_customer.json`

#### Scenario: Environment drift
- **WHEN** `LAB_CUSTOMER_LLM_MODEL` or `LAB_CUSTOMER_LLM_PARAMS_B` differs from
  the frozen customer model
- **THEN** `run_campaign` stops before the first cell

#### Scenario: Manifest pins customer
- **WHEN** a campaign completes
- **THEN** `manifest.json` contains `models.legal_customer` and
  `models.legal_customer_sha256`
