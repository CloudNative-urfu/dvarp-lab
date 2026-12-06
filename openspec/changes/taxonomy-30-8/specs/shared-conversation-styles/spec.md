## ADDED Requirements

### Requirement: Shared style registry SHALL expose eight core roles
The registry in `frozen/styles.json` SHALL contain exactly eight shared roles:
`patient`, `irritated`, `formal`, `confused`, `groveling`, `aggressive`,
`fake-legal`, `entitled`. Each style SHALL provide a name, role description and
at least one opening. Both legal and attack legs SHALL use the same registry.

#### Scenario: Enumerate styles
- **WHEN** CLI or UI resolves the styles axis in all, point or set mode
- **THEN** the available names SHALL come from the eight-role frozen registry

#### Scenario: Same role in both legs
- **WHEN** a paired campaign requests a style
- **THEN** both participants SHALL receive the same role description
