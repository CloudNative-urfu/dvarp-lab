# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/158

The legal customer model is currently only an environment variable. It is not in
`frozen/llm.json`, not in the frozen lock, and not recorded in the campaign
manifest. That makes the final campaign non-reproducible and blocks
pre-registration.

# What Changes

- Add `frozen/legal_customer.json` with Qwen3-8B and its HF commit hash.
- Refreeze `frozen/frozen.lock.json`.
- Add the customer model to `pins.manifest_pins()` and campaign manifests.
- `traffic_svc` defaults to the frozen customer model when the env name is absent.
- `run_campaign` fails closed when `LAB_CUSTOMER_LLM_MODEL` or
  `LAB_CUSTOMER_LLM_PARAMS_B` disagree with the frozen customer model.
- Update tests and docs.

# Capabilities

### Modified Capabilities
- `launcher-campaign`: the campaign manifest and startup check pin the legal
  customer model in addition to the agent/attacker roster.

# Impact

- No change to shop SQLite or run-data storage.
- `frozen.lock.json` changes; any later customer-model change requires an
  explicit refreeze.
