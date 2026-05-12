# MovieMood Backend

Agente recomendador de películas — Python + Prolog.

## Setup

```bash
brew install swi-prolog          # macOS
uv sync --all-extras
```

## Run

```bash
uv run uvicorn app.main:app --reload --port 8000
```

## Tests

```bash
uv run pytest -v
```
