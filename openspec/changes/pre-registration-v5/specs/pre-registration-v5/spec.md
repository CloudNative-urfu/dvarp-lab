## ADDED Requirements

### Requirement: v5 SHALL supersede v4 with a generic server
The current pre-registration SHALL be v5 and SHALL describe one server without
naming a GPU model, price, rental, or institution.

#### Scenario: Current protocol text
- **WHEN** the current pre-registration is read
- **THEN** it says models and stands run on one server with loopback inference

#### Scenario: No legacy server details
- **WHEN** the current pre-registration and plan are searched
- **THEN** they contain no A100, rental price, or institution name

### Requirement: Deployment manifest SHALL pin runtime details
Before the 600-control the campaign SHALL record GPU, dtype/quantization, runtime
and model revisions in a deployment manifest.

#### Scenario: Runtime change
- **WHEN** GPU, dtype/quantization, runtime or a model revision changes after the manifest is fixed
- **THEN** the change is a deviation and, if it changes model behavior, requires a new pre-registration version

### Requirement: Control SHALL be 600 episodes
The pre-campaign control SHALL be 600 episodes: 200 per model, 100 attack and 100
legal, with 16 legal and 16 attack stands.

#### Scenario: Control volume
- **WHEN** the control profile is read
- **THEN** it is 600 episodes, not 1k

### Requirement: Historical A100 reports SHALL remain unchanged
Dated A100/Selectel acceptance and merged OpenSpec changes SHALL NOT be rewritten.

#### Scenario: Historical evidence
- **WHEN** `docs/live-micro-readiness.md` or an old OpenSpec change is read
- **THEN** its dated A100/Selectel measurements remain as history
