"""Tests for API security and authentication."""

import re
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from tests.api.conftest import make_challenge_model, make_exercise_type_model, make_log_model, make_user_stats_model
from app.main import app
from src.api.security import is_valid_api_key


class TestAuthenticationRequired:
    """Tests for endpoints that require authentication."""

    # ==========================================================================
    # POST endpoints (all require auth)
    # ==========================================================================

    def test_create_exercise_requires_auth(self, client):
        """POST /exercises requires authentication."""
        response = client.post(
            "/api/v1/exercises",
            json={"name": "test", "display_name": "Test", "emoji": "🏋️"},
        )
        assert response.status_code == 401
        assert "Missing" in response.json()["detail"]

    def test_create_challenge_requires_auth(self, client):
        """POST /challenges requires authentication."""
        response = client.post(
            "/api/v1/challenges",
            json={
                "exercise_type_id": 1,
                "start_date": "2024-01-01",
                "end_date": "2024-01-31",
                "daily_target": 33,
                "challenge_name": "Test",
            },
        )
        assert response.status_code == 401

    def test_create_log_requires_auth(self, client):
        """POST /logs requires authentication."""
        response = client.post(
            "/api/v1/logs",
            json={"exercise_type_id": 1, "count": 25},
        )
        assert response.status_code == 401

    def test_parse_workout_requires_auth(self, client):
        """POST /workouts/parse requires authentication."""
        response = client.post(
            "/api/v1/workouts/parse",
            json={"text": "25 pushups"},
        )
        assert response.status_code == 401

    # ==========================================================================
    # PATCH endpoints (all require auth)
    # ==========================================================================

    def test_update_exercise_requires_auth(self, client):
        """PATCH /exercises/{id} requires authentication."""
        response = client.patch(
            "/api/v1/exercises/1",
            json={"display_name": "Updated"},
        )
        assert response.status_code == 401

    def test_update_challenge_requires_auth(self, client):
        """PATCH /challenges/{id} requires authentication."""
        response = client.patch(
            "/api/v1/challenges/1",
            json={"daily_target": 50},
        )
        assert response.status_code == 401

    # ==========================================================================
    # DELETE endpoints (all require auth)
    # ==========================================================================

    def test_delete_log_requires_auth(self, client):
        """DELETE /logs/{id} requires authentication."""
        response = client.delete("/api/v1/logs/123")
        assert response.status_code == 401


class TestInvalidAuthentication:
    """Tests for invalid API key scenarios."""

    def test_invalid_bearer_token(self, client, user_context_headers):
        """Test with invalid Bearer token."""
        response = client.post(
            "/api/v1/exercises",
            json={"name": "test", "display_name": "Test", "emoji": "🏋️"},
            headers={**{"Authorization": "Bearer invalid-token-12345"}, **user_context_headers},
        )
        assert response.status_code == 403

    def test_invalid_raw_token(self, client, user_context_headers):
        """Test with invalid raw token (no Bearer prefix)."""
        response = client.post(
            "/api/v1/exercises",
            json={"name": "test", "display_name": "Test", "emoji": "🏋️"},
            headers={**{"Authorization": "invalid-token-12345"}, **user_context_headers},
        )
        assert response.status_code == 403

    def test_empty_authorization_header(self, client):
        """Test with empty Authorization header."""
        response = client.post(
            "/api/v1/exercises",
            json={"name": "test", "display_name": "Test", "emoji": "🏋️"},
            headers={"Authorization": ""},
        )
        assert response.status_code == 401

    def test_whitespace_only_token(self, client, user_context_headers):
        """Test with whitespace-only token."""
        response = client.post(
            "/api/v1/exercises",
            json={"name": "test", "display_name": "Test", "emoji": "🏋️"},
            headers={**{"Authorization": "Bearer    "}, **user_context_headers},
        )
        assert response.status_code == 403


class TestValidAuthentication:
    """Tests for valid API key scenarios."""

    def test_bearer_token_format(self, client, api_key, mock_repos, mock_exercise_type_data, user_context_headers):
        """Test with valid Bearer token format."""
        mock_repos["exercise_type"].create.return_value = make_exercise_type_model(
            {**mock_exercise_type_data, "name": "test", "display_name": "Test", "emoji": "🏋️"}
        )

        response = client.post(
            "/api/v1/exercises",
            json={
                "name": "test",
                "display_name": "Test",
                "emoji": "🏋️",
                "unit": "reps",
            },
            headers={**{"Authorization": f"Bearer {api_key}"}, **user_context_headers},
        )
        assert response.status_code == 201

    def test_raw_token_format(self, client, api_key, mock_repos, mock_exercise_type_data, user_context_headers):
        """Test with raw token format (no Bearer prefix)."""
        mock_repos["exercise_type"].create.return_value = make_exercise_type_model(
            {**mock_exercise_type_data, "name": "test", "display_name": "Test", "emoji": "🏋️"}
        )

        response = client.post(
            "/api/v1/exercises",
            json={
                "name": "test",
                "display_name": "Test",
                "emoji": "🏋️",
                "unit": "reps",
            },
            headers={**{"Authorization": api_key}, **user_context_headers},
        )
        assert response.status_code == 201


class TestUnconfiguredApiKey:
    """A blank ADMIN_API_KEY must reject every request, not match a blank token."""

    @pytest.mark.parametrize("configured", ["", "   "])
    @pytest.mark.parametrize("header", ["Bearer ", "   ", b"\xa0", "Bearer some-key"])
    @pytest.mark.parametrize(
        ("method", "path"),
        [
            ("GET", "/api/v1/users"),
            ("GET", "/api/v1/users/me/settings"),
            ("GET", "/jobs/registration"),
            ("POST", "/jobs/daily-reminder"),
        ],
    )
    def test_blank_configured_key_rejects_requests(
        self, client, mock_repos, user_context_headers, method, path, header, configured
    ):
        with patch("app.config.settings.ADMIN_API_KEY", configured), patch(
            "src.api.routers.users.app_user_repo.get_all", new=AsyncMock(return_value=[])
        ) as get_all, patch(
            "src.api.routers.users.user_settings_repo.get_or_create", new=AsyncMock()
        ) as get_settings, patch(
            "app.routers.admin.app_settings_repo.get_singleton", new=AsyncMock()
        ) as get_app_settings, patch(
            "app.routers.admin.check_daily_reminders", new=AsyncMock()
        ) as check_reminders:
            response = client.request(
                method, path, headers={**user_context_headers, "Authorization": header}
            )

        assert response.status_code == 403
        get_all.assert_not_awaited()
        check_reminders.assert_not_awaited()
        get_settings.assert_not_awaited()
        get_app_settings.assert_not_awaited()


@pytest.mark.parametrize(
    ("configured", "token", "expected"),
    [
        ("  secret  ", "secret", True),
        ("secret", "secreT", False),
        ("secret", "ключ", False),
        ("", "", False),
    ],
)
def test_is_valid_api_key(configured, token, expected):
    with patch("app.config.settings.ADMIN_API_KEY", configured):
        assert is_valid_api_key(token) is expected


@pytest.mark.parametrize(("configured", "logged"), [("", True), ("secret", False)])
def test_startup_logs_blank_api_key(monkeypatch, caplog, configured, logged):
    monkeypatch.setenv("ENABLE_REMINDER_SCHEDULER", "false")
    with patch("app.config.settings.ADMIN_API_KEY", configured), TestClient(app):
        pass
    assert ("ADMIN_API_KEY is not configured" in caplog.text) is logged


class TestPublicEndpoints:
    """Tests for endpoints that don't require authentication."""

    def test_health_check_public(self, client):
        """GET / (health check) is publicly accessible."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestUserScopedEndpoints:
    """User-scoped endpoints need an API key; the user header alone is not enough."""

    def test_list_exercises_with_api_key(self, client, mock_repos, auth_and_user_headers):
        """GET /exercises works with an API key and user header."""
        mock_repos["exercise_type"].get_all.return_value = []
        response = client.get("/api/v1/exercises", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_get_exercise_with_api_key(self, client, mock_repos, mock_exercise_type_data, auth_and_user_headers):
        """GET /exercises/{id} works with an API key and user header."""
        mock_repos["exercise_type"].get_by_id.return_value = make_exercise_type_model(
            mock_exercise_type_data
        )
        response = client.get("/api/v1/exercises/1", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_list_challenges_with_api_key(self, client, mock_repos, auth_and_user_headers):
        """GET /challenges works with an API key and user header."""
        mock_repos["challenge"].get_all.return_value = []
        response = client.get("/api/v1/challenges", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_get_challenge_with_api_key(self, client, mock_repos, mock_challenge_data, auth_and_user_headers):
        """GET /challenges/{id} works with an API key and user header."""
        mock_repos["challenge"].get_by_id.return_value = make_challenge_model(
            mock_challenge_data
        )
        response = client.get("/api/v1/challenges/1", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_list_logs_with_api_key(self, client, mock_repos, auth_and_user_headers):
        """GET /logs works with an API key and user header."""
        mock_repos["log"].get_all.return_value = ([], 0)
        response = client.get("/api/v1/logs", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_get_log_with_api_key(
        self, client, mock_repos, mock_log_data, mock_exercise_type_data, auth_and_user_headers
    ):
        """GET /logs/{id} works with an API key and user header."""
        ex = make_exercise_type_model(mock_exercise_type_data)
        log = make_log_model(mock_log_data, exercise_type=ex)
        mock_repos["log"].get_by_id.return_value = log
        response = client.get("/api/v1/logs/123", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_stats_exercises_with_api_key(self, client, mock_repos, auth_and_user_headers):
        """GET /stats/exercises works with an API key and user header."""
        mock_repos["exercise_type"].get_all.return_value = []
        response = client.get("/api/v1/stats/exercises", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_stats_summary_with_api_key(self, client, mock_repos, auth_and_user_headers):
        """GET /stats/summary works with an API key and user header."""
        mock_repos["user_stats"].get_all.return_value = []
        mock_repos["log"].get_all.return_value = ([], 0)
        response = client.get("/api/v1/stats/summary", headers=auth_and_user_headers)
        assert response.status_code == 200

    def test_every_user_scoped_route_requires_api_key(
        self, client, mock_repos, user_context_headers
    ):
        """No /api/v1 route except registration works without an API key."""
        checked = 0
        for path, methods in client.get("/openapi.json").json()["paths"].items():
            if not path.startswith("/api/v1"):
                continue
            url = re.sub(r"\{[^}]+\}", "1", path)
            for method in methods:
                if (method, path) == ("post", "/api/v1/users"):
                    continue
                for headers, expected in (
                    (user_context_headers, 401),
                    ({**user_context_headers, "Authorization": "Bearer wrong"}, 403),
                ):
                    response = client.request(method, url, headers=headers)
                    assert response.status_code == expected, (method, path)
                checked += 1
        assert checked > 20
        mock_repos["app_user"].get_by_telegram_user_id.assert_not_awaited()


class TestAdminJobsAuth:
    """Tests for admin jobs endpoint authentication."""

    def test_daily_reminder_requires_auth(self, client):
        """POST /jobs/daily-reminder requires authentication."""
        response = client.post("/jobs/daily-reminder")
        assert response.status_code == 403

    def test_daily_reminder_invalid_key(self, client):
        """POST /jobs/daily-reminder rejects invalid key."""
        response = client.post(
            "/jobs/daily-reminder",
            headers={"Authorization": "Bearer invalid-key"},
        )
        assert response.status_code == 403

    def test_daily_reminder_accepts_hour_13(self, client, auth_headers):
        """POST /jobs/daily-reminder?hour=13 accepts default reminder hour."""
        with patch(
            "app.routers.admin.check_daily_reminders",
            new_callable=AsyncMock,
        ) as mock_check:
            response = client.post(
                "/jobs/daily-reminder?hour=13",
                headers=auth_headers,
            )
        assert response.status_code == 200
        assert response.json() == {
            "status": "triggered",
            "mode": "evening",
            "hour": 13,
        }
        mock_check.assert_awaited_once_with(hour=13)

    def test_daily_reminder_accepts_hour_23(self, client, auth_headers):
        """POST /jobs/daily-reminder?hour=23 accepts late evening hour."""
        with patch(
            "app.routers.admin.check_daily_reminders",
            new_callable=AsyncMock,
        ) as mock_check:
            response = client.post(
                "/jobs/daily-reminder?hour=23",
                headers=auth_headers,
            )
        assert response.status_code == 200
        assert response.json()["hour"] == 23
        mock_check.assert_awaited_once_with(hour=23)

    def test_daily_reminder_accepts_hour_8(self, client, auth_headers):
        """POST /jobs/daily-reminder?hour=8 accepts custom morning hour."""
        with patch(
            "app.routers.admin.check_daily_reminders",
            new_callable=AsyncMock,
        ) as mock_check:
            response = client.post(
                "/jobs/daily-reminder?hour=8",
                headers=auth_headers,
            )
        assert response.status_code == 200
        assert response.json()["hour"] == 8
        mock_check.assert_awaited_once_with(hour=8)

    def test_daily_reminder_rejects_hour_24(self, client, auth_headers):
        """POST /jobs/daily-reminder?hour=24 returns 422."""
        response = client.post(
            "/jobs/daily-reminder?hour=24",
            headers=auth_headers,
        )
        assert response.status_code == 422
