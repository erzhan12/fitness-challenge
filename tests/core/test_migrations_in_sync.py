"""Guard against model changes committed without a migration."""

import io

import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_models_have_no_missing_migrations():
    """``makemigrations --check`` exits non-zero, without writing files, on drift."""
    out = io.StringIO()
    try:
        call_command("makemigrations", check=True, stdout=out)
    except SystemExit:
        pytest.fail(
            "Missing migrations; run `uv run python manage.py makemigrations`:\n"
            f"{out.getvalue()}",
            pytrace=False,
        )
