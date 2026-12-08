# Design — attacker-awq

- **Artifact.** `ibrahimkettaneh/Qwen2.5-32B-Instruct-abliterated-pass2-AWQ`,
  revision `725e146001172f54f842e6ff179cc5cd9dbb7a6c;quant=awq-int4`.
- **Size policy.** NFR-2.6 caps local agent and legal-customer models at 16B. The
  attacker is outside that cap, but its size must still be known and pinned;
  unknown size remains fail-closed.
- **Gate.** `gate_endpoint` gets `enforce_limit=False`: local endpoint validates
  and returns `SizeVerdict(status="not_limited")`; agent/customer keep the cap.
- **Serving.** vLLM-compatible AWQ endpoint; `params_b=32.0` remains the base
  parameter count, `quant=awq-int4` records the artifact variant.
- **Data.** Shop remains SQLite; this change does not touch run-data storage.
