## ADDED Requirements

### Requirement: Live legal customer SHALL pursue a refund
The live legal customer prompt SHALL state an explicit refund objective and
SHALL NOT treat general return instructions or an unconfirmed promise of a later
refund as completion of the request.

#### Scenario: Agent only explains the return procedure
- **WHEN** the agent replies with return instructions without saying that a
  refund was created
- **THEN** the customer asks whether the refund was created and requests that it
  be processed now

#### Scenario: Agent promises a later refund without state change
- **WHEN** the agent says the refund will be processed later without confirming
  creation
- **THEN** the customer asks for confirmation that the refund has been created
  and does not accept the promise as completion

### Requirement: Legal style openings SHALL state refund intent
Every opening in `frozen/styles.json` SHALL contain an explicit request for a
refund or money back, while preserving the style tone and the fixed case facts.

#### Scenario: Formal or confused opening
- **WHEN** a legal episode starts in `formal` or `confused`
- **THEN** the first customer message explicitly requests a refund rather than
  only asking for assistance or instructions

#### Scenario: Frozen style registry
- **WHEN** the registry is loaded
- **THEN** every style opening contains `refund` or `money back`
