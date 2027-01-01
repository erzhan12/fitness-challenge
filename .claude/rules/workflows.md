# Development Workflows

## Run
```bash
make api               # FastAPI server on :8001 with reload
make dev               # Webhook dev mode (ngrok + server)
make ngrok             # ngrok tunnel to :8001
```

## Lint
```bash
make lint              # ruff check + ruff format --check
```

## Test
```bash
make test              # uv run pytest tests/ -v
uv run pytest tests/api/ -v   # API tests only
```

## Migrations
Any model change needs a migration, including changes to `validators`, `choices` or `default` that leave the schema alone. Generate it and commit it with the model change:
```bash
uv run python manage.py makemigrations
```
`tests/core/test_migrations_in_sync.py` fails when a migration is missing.
