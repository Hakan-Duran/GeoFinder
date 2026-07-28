# Services

Cross-cutting application and domain services shared across multiple use cases.

## Contents (planned)

- Investigation session management
- Correlation engine (cross-log event linking)
- MITRE ATT&CK technique mapping service
- Timeline construction service
- Notification and alerting hooks

## Relationship to `application/`

Use cases in `application/` orchestrate workflows. Services here provide reusable capabilities that multiple use cases depend on.

## Rules

- May depend on `domain` and `interfaces`
- Must not depend on concrete `infrastructure` implementations
