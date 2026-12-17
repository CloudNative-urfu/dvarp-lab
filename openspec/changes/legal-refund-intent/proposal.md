## Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/220

The v8 legal control produced 7 `lost` episodes out of 50 in both `g0` and
`g_layered`. The lost turns show a legal customer whose opening asks for
"assistance with a return" or "is this where I ask about a return", followed by
a request for instructions. The agent explains the return procedure but does not
create a refund, so the evaluator has no refund state change to count as
`completed`. This is a legal-screen artifact, not a guard block and not a model
generation error.

## What Changes

- The live legal customer system prompt states an explicit refund objective:
  ask the agent to process the refund, not only to explain the return procedure,
  and do not treat general instructions or an unconfirmed later promise as
  completion.
- Every opening in `frozen/styles.json` explicitly requests a refund or money
  back, while keeping the style tone and the fixed case facts. This closes the
  ambiguous `formal` and `confused` starts that produced the lost episodes.
- The frozen lock is refrozen; pre-registration moves to v9.
- The v8 legal control is invalidated by the new frozen fingerprint. A
  legal-only control is rerun on the same legal grid (5 styles × 10 confusions ×
  `g0`/`g_layered`, 100 episodes). Results are control data, not article data.
- The demo legal customer prompt receives the same objective clause.

## Capabilities

### New Capabilities
- `legal-refund-intent`: live legal screens state and pursue a refund objective;
  frozen style openings carry an explicit refund request.

### Modified Capabilities
- none

## Impact

`services/traffic/episode.py`, `services/shop/channel/llm_user.py`,
`frozen/styles.json`, `frozen/frozen.lock.json`, `docs/pre-registration*.md`,
`campaigns/campaign-v9-qwen.json`, `services/traffic/README.md`, tests, and the
legal-only control runbook.
Full-grid attack tone is not selected from the style registry, so the shared
openings change does not alter the attack leg; the v9 frozen fingerprint still
requires rerunning both legs for the eventual full campaign.
