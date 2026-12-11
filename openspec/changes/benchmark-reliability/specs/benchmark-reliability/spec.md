## ADDED Requirements

### Requirement: Safe failure diagnostics
The model client SHALL journal a bounded failure category and elapsed milliseconds,
and the HTTP status when available, without response bodies or exception text.

#### Scenario: Timed out inference
- **WHEN** a request times out
- **THEN** the failed request is charged once and its category is timeout
- **AND** the existing LLMUnavailable behavior and model_error closure remain

### Requirement: Fail-fast collection
The stand runner SHALL support stopping a campaign when persisted model errors
are detected, preserving raw evidence and refusing automatic merge.

#### Scenario: Failure during concurrent collection
- **WHEN** fail-fast is enabled and a complete chain record contains a model error
- **THEN** the coordinator stops its workers and exits unsuccessfully
- **AND** model_limit alone does not trigger this error policy

### Requirement: Resource-bounded benchmark
The runner SHALL support rejecting insufficient estimated RAM before service startup.

#### Scenario: Eight-stand retry profile
- **WHEN** the fixed1000-cell matrix is planned for8 stands
- **THEN** all original cells and model-specific volumes are retained
- **AND** each stand receives41 or42 episodes per model
