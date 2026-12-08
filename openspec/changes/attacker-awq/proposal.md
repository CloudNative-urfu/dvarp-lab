# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/151

The 32B attacker must run on a local endpoint, but the current 16B gate rejects it.
It also needs a quantized artifact to fit the inference server.

# What Changes

- `frozen/llm.json`: attacker is `Qwen2.5-32B-Instruct-abliterated-pass2-AWQ`
  (AWQ 4-bit) with an explicit revision tag; lock refrozen.
- `lab/modelsize.py`: `gate_endpoint(..., enforce_limit=False)` validates and
  returns the pinned size without applying the 16B cap.
- `services/attack/episode.py`: attacker gate uses `enforce_limit=False`.
- Tests/docs: attacker 32B is allowed, agent/customer >16B still rejected,
  attacker size remains mandatory.

# Capabilities

### Modified Capabilities
- `model-size-gate`: 16B applies to agents and the legal client; the attacker is
  size-pinned but not capped.

# Impact

- No change to shop SQLite or run-data storage.
- `models.pinned=true`; attacker revision includes `quant=awq-int4`.
