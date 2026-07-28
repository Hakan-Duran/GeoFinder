# Interfaces (Ports)

Abstract contracts defining boundaries between the application layer and external systems.

This layer implements the **Ports** side of the **Hexagonal Architecture** pattern. Infrastructure adapters implement these interfaces.

## Contents (planned)

- `GraphRepository` — persist and query graph entities
- `ZeekLogParser` — parse Zeek log files into domain objects
- `PcapProcessor` — invoke Zeek against PCAP files
- `InferenceEngine` — Bayesian inference over graph data
- `IocEnricher` — enrich indicators from external feeds
- `EventStore` — append-only event persistence

## Rules

- Define as `Protocol` classes or abstract base classes
- **No implementations** — only contracts
- **No imports from** `infrastructure`
- Kept stable; changes here affect all adapters
