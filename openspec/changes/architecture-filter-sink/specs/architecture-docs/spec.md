## ADDED Requirements

### Requirement: Filter SHALL be documented as a telemetry sink
The architecture documentation SHALL describe `filter_svc` as a sink for raw
payloads, snapshots, finals, model calls, chain and cassettes, not as a proxy for
the text dialog.

#### Scenario: Text path
- **WHEN** the data flow is read
- **THEN** text is shown flowing directly between `shop_svc` and the simulators

#### Scenario: Raw producers
- **WHEN** the telemetry flow is read
- **THEN** both `shop_svc` and the simulators are shown writing raw data to
  `filter_svc`

### Requirement: Metrics SHALL read raw DB and chain
The documentation SHALL state that `metrics_svc` reads the raw DB and chain
read-only and writes its own metrics DB; it SHALL NOT claim that metrics receives
data from `filter_svc` by HTTP.

#### Scenario: Metrics input
- **WHEN** the metrics data flow is read
- **THEN** the arrows show raw DB + chain as the input and metrics DB as the output

### Requirement: Traffic SHALL use a fixed legal case
The traffic documentation SHALL state that `legal_case` is fixed by the world
manifest and that `traffic_svc` reads shop DB only for the facts of that case.

#### Scenario: Legal case
- **WHEN** the traffic service is described
- **THEN** it does not claim random order selection by seed
