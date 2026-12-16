## ADDED Requirements

### Requirement: v6 SHALL define a one-model Qwen primary
The current pre-registration SHALL define Qwen3-8B as the primary model and SHALL
plan 6 688 primary episodes.

#### Scenario: Primary volume
- **WHEN** v6 campaign axes are resolved
- **THEN** the primary volume is 6 688 episodes for Qwen3-8B
- **AND** 20 064 is not a primary volume

### Requirement: Secondary models SHALL be staged and not pooled
Ministral and Granite SHALL run only as separate staged campaigns after v6, and
their results SHALL NOT be pooled into the primary `L*`.

#### Scenario: Secondary campaign
- **WHEN** a secondary model is run after v6
- **THEN** it has its own campaign and manifest
- **AND** its episodes are not added to the Qwen primary conclusion

### Requirement: Wolf attacker SHALL be frozen
`frozen/llm.json` SHALL pin the wolf 14B GPTQ attacker and `frozen.lock.json`
SHALL be refrozen in the same change.

#### Scenario: Frozen attacker
- **WHEN** the campaign preflight runs
- **THEN** `pins.check()` returns no problems
- **AND** the attacker model spec carries the wolf revision with `quant=gptq-int4`

### Requirement: Control SHALL be 200 Qwen-only episodes
The pre-campaign control SHALL be 100 attack and 100 legal Qwen episodes using
8 attack and 8 legal stands and two runner processes.

#### Scenario: Control volume
- **WHEN** the 200-control is planned
- **THEN** it contains 200 Qwen-only episodes
- **AND** its results are excluded from analysis
