# Core

Shared foundational primitives used across all layers.

## Contents (planned)

- Custom exception hierarchy
- Common type aliases and protocols
- Base classes for domain entities
- Shared constants and enums

## Rules

- **No business logic** — only cross-cutting primitives
- **No infrastructure dependencies** — must remain framework-agnostic
- **No imports from** `application`, `infrastructure`, or `cli`
