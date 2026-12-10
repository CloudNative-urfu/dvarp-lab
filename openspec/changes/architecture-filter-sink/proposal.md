# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/174

The architecture docs described `filter_svc` as a proxy for the text dialog and
said that it returns text to the simulators. The code does the opposite:
`traffic_svc` and `attack_svc` call `shop_svc /turn` directly, while `filter_svc`
is a telemetry sink for raw payloads, snapshots, finals, model calls, chain and
cassettes.

# What Changes

- Describe `filter_svc` as a telemetry sink, not a text proxy.
- State that text flows directly between `shop_svc` and the simulators.
- State that `shop_svc` and the simulators are both raw producers for `filter_svc`.
- Clarify that `metrics_svc` reads the raw DB and chain, not `filter_svc` by HTTP.
- Clarify that `traffic_svc` uses a fixed `legal_case` and only reads shop DB facts.

# Capabilities

### Modified Capabilities
- `architecture-docs`: service responsibilities and data-flow descriptions.

# Impact

Documentation and a service docstring only. No runtime behavior changes.
