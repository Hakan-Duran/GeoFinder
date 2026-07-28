# Infrastructure

Concrete adapters that implement `interfaces/` ports and integrate with external systems.

## Submodules

| Module | Purpose |
|---|---|
| `zeek/` | Zeek invocation, log discovery, PCAP processing |
| `neo4j/` | Neo4j driver, Cypher queries, graph persistence |
| `parser/` | Zeek log format parsers (conn.log, dns.log, etc.) |
| `graph/` | Graph construction, entity/relationship mapping |
| `containerlab/` | Containerlab topology deployment and management |
| `storage/` | File system, object storage, and artifact persistence |

## Rules

- Implements interfaces defined in `interfaces/`
- **May import from** `domain` and `interfaces`
- **Must not be imported by** `domain`
- Each submodule is independently testable with integration tests
