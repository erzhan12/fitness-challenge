"""Guard against model changes committed without a migration."""

import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_models_have_no_missing_migrations():
    """``makemigrations --check`` exits with SystemExit(1) when a migration is missing."""
    call_command("makemigrations", check=True, dry_run=True, verbosity=1)
