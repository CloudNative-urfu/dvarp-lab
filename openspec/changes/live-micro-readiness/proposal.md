# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/153

Llama access was rejected. The owner approved Ministral 3 8B Instruct BF16
and a 96-episode technical readiness run before the research campaign.

# What Changes

- Replace the unavailable agent with a pinned public BF16 checkpoint.
- Version the pre-registration and refreeze the roster explicitly.
- Fix three sequential 32-episode readiness specifications and acceptance criteria.
- Keep readiness data separate from research data; do not tune guards on outcomes.

# Capabilities

### Added Capabilities
- `live-micro-readiness`: reproducible technical acceptance of all three agents.

# Impact

Frozen model roster, frozen lock, pre-registration, deployment runbook and
technical campaign specifications. Production readiness still requires live evidence.
