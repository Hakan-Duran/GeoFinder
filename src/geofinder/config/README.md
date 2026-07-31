# Config

Application configuration management using `pydantic-settings`.

## Behavior

- Settings are loaded from environment variables.
- `.env` is read from the **project root** (next to `pyproject.toml`), even when you run `geofinder` from another directory.
- An optional `.env` in the current working directory can override project values.
- Copy `.env.example` to `.env` in the project root; `pip install -e` does **not** copy or create `.env`.
