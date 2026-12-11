# Design

A top-level unit_specs list composes non-nested full_grid specifications.
Each part retains launcher semantics, receives a unique run-id prefix, and
the combined units are balanced globally with the existing LPT algorithm.
Explicit legs restrict units instead of silently running both legs.

For each agent,32 base units contain10 episodes each:8 configs ×2 legs ×2
seed selections. Attack units select5 goals and2 tactics; legal units select5
styles and2 confusion modes. Cyclic selections cover all7/30/8/4 axis values.
Additional14/13/13 deterministic hash-selected cells give334/333/333 episodes.
All agents share the320-cell core; no outcomes influence selection.
The plan is a coverage sample, not a statistically representative estimate of
every interaction or an evaluation of defenses. Limits and weights do not change.

Runner appends stage timestamps to timing.jsonl. Resource sampling and backup
timing are external operational evidence. Setup, execution, cleanup and merge
are reported separately; incomplete runs remain incomplete when budget ends.
