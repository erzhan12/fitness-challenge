# Code Style & Guardrails

## Workflow
1. For a new feature, a schema or API change, or unclear requirements, describe the approach and wait for approval. Otherwise start, and say what you changed
2. If >3 files affected, break into smaller tasks
3. Track work in GitHub Issues, as described in `AGENTS.md`
4. After writing code, list what could break and suggest tests
5. Bug fixes start with a reproducing test

## Non-Obvious Patterns
- Business logic lives in `src/api/services.py`, not in route handlers
- Pydantic models for all request/response schemas in `src/api/models.py`
- Feature plans go in `docs/features/NNNN_PLAN.md` with sequential numbering
- API tests mock the repositories with the `mock_repos` fixture from `tests/api/conftest.py`; tests that need real SQL use `@pytest.mark.django_db` (in-memory SQLite)

## Safety Rules
- Editing files tracked by git needs no confirmation. Ask before overwriting or deleting anything git cannot restore: uncommitted changes you did not make, untracked files, `.env`, and any database under `data/`, tracked or not
- No `rm`, `del`, `rmdir`, or `rm -rf` without explicit approval
- Package installs: explain what, why, and impact before proceeding
- Database migrations: always confirm before running; never drop tables without approval
- When in doubt, explain the command in plain language and ask before running

## Self-Improvement Loop
- When I correct you, update `tasks/lessons.md` with pattern and prevention rule
- Review `tasks/lessons.md` at the start of every session