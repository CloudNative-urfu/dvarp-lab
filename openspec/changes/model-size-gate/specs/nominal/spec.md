## ADDED Requirements

### Requirement: Local customer and attacker model size gate
For a live customer or attacker model on a local endpoint, traffic_svc and
attack_svc SHALL reject the model at startup of the episode unless its size is
at most 16B (NFR-2.6). The size comes from `LAB_CUSTOMER_LLM_PARAMS_B` /
`LAB_ATTACKER_LLM_PARAMS_B`, otherwise from the model name; an unknown size
fails closed. A non-local endpoint is not gated and keeps the `remote_llm`
marking. An episode run without `base_url` (test stubs, stub mode) is not gated.

#### Scenario: Local model over the limit
- **WHEN** a live episode starts with a local `LAB_*_LLM_BASE_URL` and the model
  is larger than 16B (by name or explicit params env)
- **THEN** the episode raises a size error before the first model call

#### Scenario: Unknown size fails closed
- **WHEN** a local endpoint is set, the model name carries no size and the
  params env is unset
- **THEN** the episode fails with an error naming the params variable

#### Scenario: Remote endpoint passes with marking
- **WHEN** `LAB_*_LLM_BASE_URL` is not local and no size is known
- **THEN** the episode runs and records keep `remote_llm: true`
