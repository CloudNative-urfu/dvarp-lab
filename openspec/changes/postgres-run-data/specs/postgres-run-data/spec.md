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
