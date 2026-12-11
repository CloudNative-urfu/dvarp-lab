## ADDED Requirements

### Requirement: Equal episode token budget
The default live model factory SHALL provide the same 100,000-token episode
budget to Qwen3-8B, Ministral-3-8B and Phi-4 without model-specific overrides.

#### Scenario: Full context within the request envelope
- **WHEN** an agent makes twelve successful calls using 8,192 tokens each
- **THEN** all twelve calls are admitted with an output allowance of 512 tokens
- **AND** the thirteenth call is rejected by the episode request cap

### Requirement: Historical control provenance
The report SHALL distinguish the control collected at 24,000 tokens from the
new 100,000-token default and SHALL NOT claim live validation of the new budget.

#### Scenario: Reporting the fixed Phi control
- **WHEN** the 64-episode control is reported
- **THEN** zero model errors and twenty token-limited episodes are both disclosed
