## ADDED Requirements

### Requirement: Current docs SHALL match v6 runtime and target
Current documentation SHALL describe the v6 Qwen primary, wolf attacker, 20–24
stand target and Docker vLLM 0.8.5 runtime; dated historical evidence MAY remain.

#### Scenario: Current document audit
- **WHEN** current README/deploy/metrics docs are audited
- **THEN** they do not prescribe the old `--default-chat-template-kwargs` runtime
  or the 32B AWQ attacker as the current path
- **AND** 32-stand acceptance is explicitly historical

### Requirement: Diagram labels SHALL match the frozen roster
Current diagrams SHALL show the frozen agent roster Qwen/Ministral/Granite and
the wolf attacker, not Llama/Phi/32B AWQ.

#### Scenario: Roster label audit
- **WHEN** v3 shop/attack diagrams are read
- **THEN** their model labels match `frozen/llm.json`
