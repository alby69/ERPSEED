import pytest

from backend.create_admin import bootstrap_admin, validate_bootstrap_credentials
from backend.extensions import db
from backend.modules.users.infrastructure.models import User


def test_validate_bootstrap_credentials():
    assert validate_bootstrap_credentials(
        "  ADMIN@Example.COM  ",
        "StrongPassword123!",
    ) == "admin@example.com"


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("not-an-email", "StrongPassword123!"),
        ("admin@example.com", "short"),
    ],
)
def test_validate_bootstrap_credentials_rejects_invalid_values(email, password):
    with pytest.raises(ValueError):
        validate_bootstrap_credentials(email, password)


def test_bootstrap_creates_first_owner(app):
    with app.app_context():
        bootstrap_admin(
            "admin@example.com",
            "StrongPassword123!",
            app=app,
        )
        user = User.query.filter_by(email="admin@example.com").one()

        assert user.role == "owner"
        assert user.is_active is True
        assert user.check_password("StrongPassword123!")


def test_bootstrap_refuses_second_admin(app):
    with app.app_context():
        bootstrap_admin(
            "admin@example.com",
            "StrongPassword123!",
            app=app,
        )

    with app.app_context():
        with pytest.raises(RuntimeError, match="gia un amministratore"):
            bootstrap_admin(
                "other@example.com",
                "AnotherStrongPassword123!",
                app=app,
            )
