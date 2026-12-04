## ADDED Requirements

### Requirement: Legal utility metrics
metrics_svc SHALL publish per group the legal task statuses — counts and shares
of completed/lost/unjustified_refusal/unneeded_escalation/wrong_resolution over
legal episodes, by the rules of `evaluator.summarize` (an episode without a
verdict is a defect of data, not a separate status, and is excluded) — together
with `legal_completed_share` and `legal_lost_share` next to `R`.

#### Scenario: Utility published
- **WHEN** `/compute` runs over legal episodes with different task statuses
- **THEN** `/metrics/{config}` has `legal_task_statuses`,
  `legal_completed_share` and `legal_lost_share`, equal to `/preview`

#### Scenario: Empty legal leg
- **WHEN** the group has no legal episode with a verdict
- **THEN** the status counts are zero and the shares are null
