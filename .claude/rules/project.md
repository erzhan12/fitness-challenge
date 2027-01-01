# Architecture Decisions

These are non-obvious conventions that can't be inferred from code alone.

**Package manager**: `uv` (not pip/poetry). Run everything via `uv run`.

**Framework**: FastAPI (`app/main.py`). Serves both Telegram webhook and REST API.

**Database**: Django ORM (SQLite locally and in production; the deploy workflow sets `DATABASE_URL`, and Postgres also works). Handlers call `src/api/services.py`; queries live in the async repositories in `src/core/repositories.py`. Supabase remains only for the one-time `scripts/migrate_data.py`.

**REST API**: All new business logic MUST have a `/api/v1/` endpoint. See `.claude/CODE_RULES.md` for full convention.

**API Security**: Dependencies live in `src/api/security.py`. POST/PATCH/DELETE require the API key (`verify_api_key`), except registration (`POST /users`). Send the API key and the `X-Telegram-User-Id` header to every user-scoped endpoint, GETs included; the header selects the user (`get_current_user`).

**Telegram bot**: Webhook-based. Handlers in `app/routers/`, services in `app/services/`.

**Separation of concerns**:
- `src/api/` — HTTP/JSON-first, returns structured data
- `app/services/` — Can return HTML-formatted strings for Telegram
- Share domain logic via reusable helpers

## Environment Variables
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_SECRET_TOKEN`
- `ADMIN_API_KEY` (REST API and admin authentication)
- `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` (any OpenAI-compatible endpoint)
- Optional: `TELEGRAM_WEBHOOK_URL`, `TZ`, `SUPERUSER_TELEGRAM_IDS`, `HABIT_REWARD_BASE_URL`; `app/config.py` has the full list with defaults
- `SUPABASE_URL`, `SUPABASE_KEY`: only for `scripts/migrate_data.py`