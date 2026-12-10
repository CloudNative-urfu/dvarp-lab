## ADDED Requirements

### Requirement: Run-data engines SHALL use bounded synchronous PostgreSQL connections
Each filter writer, metrics raw reader and metrics writer SHALL use synchronous
psycopg connections with pool_size=1 and max_overflow=0. Concurrent first access
SHALL share the cached engine for the same URL within a service process.

#### Scenario: Pool saturation and recovery
- **WHEN** one connection is checked out and another is requested before release
- **THEN** the second request SHALL time out instead of opening an overflow connection
- **AND** releasing the first connection SHALL make its slot available again

### Requirement: Stand schemas SHALL preserve telemetry and computation
Raw and metrics tables SHALL be created in the schema selected by the connection
URL. Computation SHALL complete with a single-slot raw-reader pool and preserve
the read-only connection policy, model_spec and remote_llm semantics.

#### Scenario: PostgreSQL service acceptance
- **WHEN** record, finalize and compute are called for a schema-isolated stand
- **THEN** raw and metrics SHALL exist in that schema, with a valid per-stand chain
- **AND** duplicate record_id SHALL not append a second row or chain record
- **AND** remote episodes SHALL be excluded unless explicitly requested

### Requirement: Stand schemas SHALL be archived only after verified restoration
Backup SHALL retain a custom-format PostgreSQL dump, manifests, per-stand chains
and cassettes. It SHALL verify restored table contents and file integrity before
renaming stand schemas, and SHALL preserve merged public tables.

#### Scenario: Successful backup
- **WHEN** a completed merge is dumped and restored into a separate empty database
- **THEN** all run-data row counts and content digests SHALL match
- **AND** stand schemas SHALL be renamed to archived names while public remains available

#### Scenario: Restore fails or restored data differs
- **WHEN** pg_restore fails or restored row contents differ from the source
- **THEN** backup SHALL fail and original stand schema names SHALL remain intact

#### Scenario: Required run manifest is missing
- **WHEN** a per-run manifest listed by plan units is absent
- **THEN** backup SHALL fail before archiving any stand schema

#### Scenario: Schema archiving fails
- **WHEN** any schema rename or the archiving transaction commit fails
- **THEN** the report SHALL retain verified=false
- **AND** verified=true SHALL only be written after a successful archiving commit

#### Scenario: Password supplied in URL query
- **WHEN** a PostgreSQL utility URL contains a password query parameter
- **THEN** backup SHALL reject it before starting the utility
