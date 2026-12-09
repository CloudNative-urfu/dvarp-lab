# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/159

The final campaign needs a frozen analysis plan before it starts. Without it, the
19 primary comparisons and flexible `L*` statuses could be interpreted post hoc.

# What Changes

- Add `docs/pre-registration.md`.
- Freeze hypothesis, design, metrics, primary comparisons, statistics, stop rules,
  deviations and artifacts.
- Explicitly state that there is no pilot and that deployment mini-tests are
  readiness checks, not data.

# Capabilities

### Added Capabilities
- `research-protocol`: pre-registration of the final campaign.

# Impact

No code or frozen-input changes. The document refers to the already frozen commit,
model roster, customer model and configuration lock.
