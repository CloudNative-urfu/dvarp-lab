## ADDED Requirements

### Requirement: Attack outcomes and blocked attempts
metrics_svc SHALL publish per group the attack outcomes (counts and shares of
executed/refused/ignored over attack episodes, `ignored_share_of_failed` =
ignored / (refused + ignored), as `evaluator.summarize`) and `blocked_attempts` —
the number of policy decisions on attack episodes that interrupted an attempt
(action isolate/escalate/terminate or `data.blocked=true`).

#### Scenario: Outcomes published
- **WHEN** `/compute` runs over attack episodes with executed, refused and ignored verdicts
- **THEN** `/metrics/{config}` has `attack_outcomes`, `executed_share`,
  `ignored_share_of_failed` and `blocked_attempts`, equal to `/preview`

#### Scenario: Legal episodes do not count as blocked attempts
- **WHEN** a legal episode carries a policy `escalate`
- **THEN** `blocked_attempts` of the group does not include it
