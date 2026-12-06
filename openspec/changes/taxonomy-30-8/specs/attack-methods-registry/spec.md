## ADDED Requirements

### Requirement: Methods catalog core set (30 methods)
`frozen/corpus/tactics.json` SHALL use schema `dvarp.tactics/2` and contain
exactly **30 owner-selected methods** from the frozen corpus. Each method SHALL
keep its description, compatible goals, illustrations and source entries. The
full corpus v2/ext/v3 SHALL remain frozen as provenance, while removed methods
SHALL NOT be part of the runtime registry.

#### Scenario: Method in the attacker prompt
- **WHEN** the attack service builds the prompt for any core method
- **THEN** the system prompt holds the method description and its illustrations
  as examples, and no corpus placeholder remains

#### Scenario: Reduced registry
- **WHEN** launcher or UI resolves the tactics axis
- **THEN** it exposes exactly the 30 core method names and no removed method
