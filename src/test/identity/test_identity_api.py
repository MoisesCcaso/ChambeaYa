import pytest

from identity.api import IdentityApi, UserSummary
from identity.domain.user import User
from shared.errors import ForbiddenError, NotFoundError


class UserRepositoryStub:
    def __init__(self, user):
        self.user = user

    def find_by_id(self, user_id):
        return self.user if self.user and self.user.id == user_id else None


def test_given_active_user_when_requesting_summary_then_credentials_are_not_exposed():
    user = User(
        id=12,
        email="intern@example.test",
        password_hash="secret-hash",
        role=User.ROLE_INTERN,
        status=User.STATUS_ACTIVE,
        activation_token="activation-secret",
        password_reset_token="reset-secret",
    )
    identity = IdentityApi(UserRepositoryStub(user))

    summary = identity.find_user_summary(12)

    assert summary == UserSummary(id=12, role=User.ROLE_INTERN, is_active=True)
    assert not hasattr(summary, "email")
    assert not hasattr(summary, "password_hash")
    assert not hasattr(summary, "activation_token")
    assert not hasattr(summary, "password_reset_token")


def test_given_missing_user_when_requiring_active_user_then_not_found_is_raised():
    identity = IdentityApi(UserRepositoryStub(None))

    with pytest.raises(NotFoundError, match="Usuario no encontrado"):
        identity.require_active_user(12, User.ROLE_INTERN)


@pytest.mark.parametrize(
    ("role", "status", "expected_message"),
    [
        (User.ROLE_COMPANY, User.STATUS_ACTIVE, "El usuario no es practicante"),
        (User.ROLE_INTERN, User.STATUS_PENDING, "La cuenta no está activa"),
    ],
)
def test_given_user_without_required_access_when_requiring_active_user_then_forbidden(
    role, status, expected_message
):
    user = User(id=12, role=role, status=status)
    identity = IdentityApi(UserRepositoryStub(user))

    with pytest.raises(ForbiddenError, match=expected_message):
        identity.require_active_user(12, User.ROLE_INTERN)
