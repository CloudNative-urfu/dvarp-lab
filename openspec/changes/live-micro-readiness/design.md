# Design

Use the official Ministral BF16 checkpoint at
fb3313d27dd71163eb24636a1845883489b542f2, with 8.91802624 billion total
parameters reported by the public model metadata. Replacement is due to access,
not observed attack outcomes. Preserve the prior v2 protocol in version control.

Phi keeps its frozen weights but uses an explicitly versioned Jinja template
with the Hermes text tool-call protocol. Unit tests check ordinary Phi chat
format and preservation of tool definitions, calls and results. Jinja2 is a
dev-only dependency, locked with uv; the inference runtime renders the template.
Serialization success does not demonstrate model tool-use reliability.

Run Qwen, Ministral and Phi sequentially, with separate PostgreSQL databases
and artifact directories. Each specification selects eight configurations,
two legs and seeds 0–1, with one scenario per leg and a 16-turn budget.
32 runner units each contain one episode and occupy all 32 stands.

Readiness requires a working tool-result round trip for every agent, real
customer/attacker/Guardian calls, complete telemetry, verified chains, exact
merge and restored backup. Expected policy refusals are not infrastructure errors.
Aborted attempts during resume remain identifiable; the planned total counts
completed planned episodes, not all historical attempts.

GPU rental waits for local checks, deployment preparation and a cost estimate
within the confirmed remainder of the original 800 RUB budget. A heartbeat is
not a reliable rental termination mechanism. Do not promise full-campaign
throughput from a small technical run.
# Live acceptance correction

The first 96 clean episodes exposed missing Guardian request-response cassette
entries despite valid guard signals and costs. Guard model construction now
receives the same episode sink as the agent. No guard decisions, weights,
generation settings or cost accounting change. A service regression test
checks delivery to filter and the text-only external response boundary.
