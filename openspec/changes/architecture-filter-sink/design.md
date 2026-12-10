# Design — filter as telemetry sink

- The text barrier is the `shop_svc /turn` response: it returns only text, status
  and closure state. Raw data never travels in that response.
- `traffic_svc` and `attack_svc` call `shop_svc /turn` directly. They do not receive
  text from `filter_svc`.
- `shop_svc` sends `text + raw + snapshot` to `filter_svc /record`.
- `traffic_svc` and `attack_svc` send their own `llm_calls`, `model_spec` and
  scenario metadata to `filter_svc /record`.
- `filter_svc` stores raw DB rows, chain, cassettes and finals. `/text` and
  `/dialog` are read APIs for UI/analysis.
- `metrics_svc` reads the raw DB and chain read-only and writes its own metrics DB.
- `traffic_svc` uses the single fixed `legal_case` from the world manifest and
  reads shop DB only for the facts of that case.
