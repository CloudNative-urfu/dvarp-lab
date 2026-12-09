# Design — legal-customer-freeze

- **Artifact.** `Qwen/Qwen3-8B`, revision
  `b968826d9c46dd6066d109eabc6255188de91218`, `params_b=8.0`.
- **Why a separate file.** `frozen/llm.json` is keyed by model name and already
  contains Qwen3-8B as an agent. A second entry with the same name would collide.
  The legal customer is a simulator role, not a second agent; a separate frozen
  file keeps the roster schema unchanged.
- **Runtime default.** `traffic_svc` uses the frozen name when
  `LAB_CUSTOMER_LLM_MODEL` is unset.
- **Fail-closed check.** Before a campaign, `run_campaign` compares env model name
  and optional parameter count with `frozen/legal_customer.json`. A mismatch
  stops the run.
- **Manifest.** `models.legal_customer` and `models.legal_customer_sha256` are
  written next to the existing roster pins.
- **Data.** Shop remains SQLite; this change does not touch run-data storage.
