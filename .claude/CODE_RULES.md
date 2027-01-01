# Project Coding Rules

## REST API Convention

**IMPORTANT**: For any new business logic function that handles:
- Exercise operations (create, update, list, delete)
- Challenge operations
- Log operations
- Stats computations
- User operations
- Workout parsing or processing

You MUST also create a corresponding REST API endpoint under `/api/v1/`.

### Required Steps for New Functions:

1. **Implement business logic** in `src/api/services.py`
   - Keep logic independent of HTTP/Telegram specifics
   - Return structured data (not HTML strings)
   - Reuse existing domain helpers from `app/services/workout_service.py` where applicable

2. **Create REST API endpoint** in the appropriate router:
   - `src/api/routers/exercises.py` - Exercise type management
   - `src/api/routers/challenges.py` - Challenge management
   - `src/api/routers/logs.py` - Exercise log operations
   - `src/api/routers/stats.py` - Statistics and progress
   - `src/api/routers/workouts.py` - Workout parsing and AI features
   - `src/api/routers/exception_days.py` - Challenge rest days
   - `src/api/routers/settings.py` - Reminder settings
   - `src/api/routers/users.py` - Registration, profiles, approval

3. **Define Pydantic models** in `src/api/models.py`:
   - Request models (e.g., `ExerciseLogCreate`, `ChallengeUpdate`)
   - Response models (e.g., `ExerciseStatsOut`, `LogCreateResponse`)
   - Include field descriptions and examples for OpenAPI docs

4. **Add unit tests** in `tests/api/`:
   - Happy path scenarios
   - Error cases (404, 400, 422)
   - Authentication/authorization (401, 403)
   - Edge cases (empty results, invalid input)
   - Use the `mock_repos` fixture so tests never reach a real database

5. **Security and authentication**:
   - All POST/PATCH/DELETE endpoints MUST require API key authentication, except registration (`POST /users`)
   - User-scoped endpoints, GETs included, take both the API key and the `X-Telegram-User-Id` header, which selects the user (`get_current_user`)
   - Use the `verify_api_key` and `get_current_user` dependencies from `src/api/security.py`

6. **OpenAPI documentation**:
   - Add `summary` and `description` to endpoints
   - Use appropriate `tags` (Exercises, Challenges, Logs, Stats, Workouts)
   - Define `response_model` explicitly
   - Document error responses in `responses` parameter
   - Add docstrings explaining parameters and behavior

### Example Implementation:

Follow `update_existing_challenge` in `src/api/routers/challenges.py`: it has the decorator metadata, both auth dependencies, and the 404 handling.

### Exception: Internal Helpers

You do NOT need to create API endpoints for:
- Pure utility functions (date parsing, formatting, etc.)
- Internal Telegram-specific handlers
- Database migration helpers
- Cron job internals (unless exposing as admin endpoint)

## Code Organization

### Project Structure
```
src/api/              # REST API layer
├── models.py         # Pydantic request/response models
├── security.py       # Authentication dependencies
├── services.py       # Business logic (database operations)
└── routers/          # HTTP endpoint definitions
    ├── exercises.py
    ├── challenges.py
    ├── exception_days.py
    ├── logs.py
    ├── stats.py
    ├── workouts.py
    ├── settings.py
    └── users.py

src/core/             # Django models, repositories, migrations, admin, validators

app/                  # Telegram bot layer
├── main.py           # FastAPI app + router registration
├── models.py         # Telegram-specific models
├── routers/          # Telegram webhook and admin endpoints
└── services/         # Existing Telegram-focused services
```

### Separation of Concerns
- **`src/api/`** - HTTP/JSON-first, returns structured data
- **`app/services/`** - Can return HTML-formatted strings for Telegram
- Share domain logic by extracting pure computations into reusable helpers

## Testing Standards

### Test File Organization
- One test file per router: `test_exercises.py`, `test_challenges.py`, etc.
- Group tests by endpoint using test classes
- Use descriptive test names: `test_create_log_unauthorized`, `test_list_challenges_filter_active`

### Required Test Coverage
- ✅ Success cases (200, 201)
- ✅ Not found (404)
- ✅ Bad request (400)
- ✅ Validation errors (422)
- ✅ Unauthorized (401)
- ✅ Forbidden (403)
- ✅ Empty results
- ✅ Pagination
- ✅ Filters and query parameters

### Mock Pattern
```python
from tests.api.conftest import make_exercise_type_model

def test_create_exercise_success(
    client, auth_and_user_headers, mock_repos, mock_exercise_type_data
):
    """Test successful creation of exercise type."""
    mock_repos["exercise_type"].create.return_value = make_exercise_type_model(
        mock_exercise_type_data
    )

    response = client.post(
        "/api/v1/exercises",
        json={"name": "pushups", "display_name": "Push-ups", "emoji": "💪"},
        headers=auth_and_user_headers,
    )

    assert response.status_code == 201
    assert response.json()["name"] == "pushups"
```

## Documentation

### Code-Level Documentation
Primary documentation lives in the code:
- FastAPI endpoint decorators (summary, description, tags, responses)
- Function docstrings
- Pydantic model field descriptions

### Auto-Generated Docs
FastAPI automatically generates:
- `/docs` - Swagger UI (interactive testing)
- `/openapi.json` - OpenAPI 3 specification

### High-Level Docs
- `docs/features/0003_PLAN.md` - Architecture and design decisions
- This file (`.claude/CODE_RULES.md`) - Development conventions

## Git Workflow

When adding new endpoints:
1. Create feature branch from `main`
2. Implement endpoint + tests
3. Run tests: `uv run pytest tests/api/`
4. Verify docs at `http://localhost:8001/docs`
5. Commit with descriptive message
6. Create PR for review

---

**Remember**: Every new business function should be accessible via the REST API. The API is the primary interface for all operations.
