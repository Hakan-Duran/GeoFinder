# Config

Application configuration management using `pydantic-settings`.

## Contents (planned)

- `Settings` model with environment variable binding
- Neo4j, Zeek, and logging configuration sections
- Environment-specific overrides (development, staging, production)

## Rules

- Configuration is loaded at the application boundary
- Domain layer must not depend on this module
- Secrets come from environment variables, never hardcoded
