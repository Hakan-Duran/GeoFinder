# Domain

The heart of GeoFinder — pure business logic with zero external dependencies.

## Contents (planned)

- **Entities**: Host, IPAddress, Connection, DNSQuery, HTTPTransaction, etc.
- **Value objects**: Port, Timestamp, Protocol, IOC, MITRETechnique
- **Aggregates**: NetworkSession, AttackPath, Investigation
- **Domain events**: ConnectionObserved, AnomalyDetected
- **Domain services**: Pure business rules that don't belong to a single entity

## Rules

- **No imports from** `infrastructure`, `application`, or `cli`
- **No I/O** — no database, file system, or network calls
- **Fully testable** without mocks for external systems
