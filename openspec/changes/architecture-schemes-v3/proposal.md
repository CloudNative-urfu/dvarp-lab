# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/178

The architecture page still pointed to the old `docs/scheme.svg`. New v3
diagrams were added by parts, so the page should use the new overall scheme and
the per-service, telemetry, metrics and legend diagrams.

# What Changes

- Replace the old `scheme.svg` link in `docs/architecture.md`.
- Add a `Схемы v3` section with:
  - overall scheme;
  - `shop_svc`;
  - `traffic_svc`;
  - `attack_svc`;
  - `filter_svc`;
  - what `filter_svc` collects;
  - `metrics_svc`;
  - main metrics;
  - legend.

# Capabilities

### Modified Capabilities
- `architecture-docs`: architecture diagrams and their references.

# Impact

Documentation and SVG assets only. No runtime behavior changes.
