## ADDED Requirements

### Requirement: Documentation SHALL point to current architecture
README and `docs/agent-manual.md` SHALL reference `docs/architecture.md` for the
current v3 diagrams instead of the old `docs/scheme.svg`.

#### Scenario: Architecture link
- **WHEN** a reader opens README or the agent manual
- **THEN** the polygon scheme link points to `docs/architecture.md`

### Requirement: Status text SHALL match current readiness
The agent manual SHALL describe PostgreSQL stub acceptance and backup/restore as
done, while full live load and the full campaign remain ahead.

#### Scenario: PostgreSQL status
- **WHEN** the open-places section is read
- **THEN** it does not claim PostgreSQL is unexercised

### Requirement: Campaign plan SHALL use v3 wording
`docs/pre-registration-plan.md` SHALL refer to the v3 pre-registration.

#### Scenario: Campaign plan wording
- **WHEN** the plan is searched for v2 pre-registration references
- **THEN** none remain
