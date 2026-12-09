"""Public API of the identity context: the only thing other contexts may use from it."""

from dataclasses import dataclass

from identity.domain.user import User
from shared.errors import ForbiddenError, NotFoundError

__all__ = ["IdentityApi", "UserSummary"]


@dataclass(frozen=True)
class UserSummary:
    id: int
    role: str
    is_active: bool


class IdentityApi:
    def __init__(self, user_repository):
        self._users = user_repository

    def require_active_user(self, user_id, role):
        """Validate identity access without exposing the User domain entity."""
        user = self._find_user(user_id)
        if user is None:
            raise NotFoundError("Usuario no encontrado")
        if user.role != role:
            role_name = "practicante" if role == User.ROLE_INTERN else "empresa"
            raise ForbiddenError(f"El usuario no es {role_name}")
        if user.status != User.STATUS_ACTIVE:
            raise ForbiddenError("La cuenta no está activa")

        return UserSummary(id=user.id, role=user.role, is_active=True)

    def find_user_summary(self, user_id):
        """Return only identity data needed by other bounded contexts."""
        user = self._find_user(user_id)
        if user is None:
            return None
        return UserSummary(
            id=user.id,
            role=user.role,
            is_active=user.status == User.STATUS_ACTIVE,
        )

    def _find_user(self, user_id):
        return self._users.find_by_id(user_id)
