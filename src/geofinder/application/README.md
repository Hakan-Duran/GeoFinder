# Application

Use cases and application-level orchestration.

## Contents (planned)

- **Use cases**: IngestPcap, ParseZeekLogs, BuildGraph, RunInference, HuntThreat
- **DTOs**: Input/output models for use case boundaries
- **Orchestration**: Coordinate domain objects and ports without knowing adapter details

## Rules

- Depends on `domain` and `interfaces` (ports)
- **Never imports** concrete `infrastructure` implementations
- Each use case has a single responsibility
- Use dependency injection for port implementations

## Relationship to `services/`

- `application/` — discrete use cases (commands/queries)
- `services/` — shared orchestration logic reused across multiple use cases
