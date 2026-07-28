# Tests

GeoFinder test suite organized by scope.

## Structure

| Directory | Purpose |
|---|---|
| `unit/` | Fast tests with no external dependencies |
| `integration/` | Tests requiring Neo4j, Zeek, or other services |

## Conventions

- Mirror the `src/geofinder/` package structure
- Use `@pytest.mark.unit` and `@pytest.mark.integration` markers
- Shared fixtures in `conftest.py`
- Integration tests may use Docker Compose services

## Running

```bash
pytest                  # all tests
pytest -m unit          # unit only
pytest -m integration   # integration only
pytest --cov=geofinder  # with coverage
```
