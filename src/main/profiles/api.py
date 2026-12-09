"""Public API of the profiles context: the only thing other contexts may use from it."""

from dataclasses import dataclass

__all__ = ["CompanyRef", "InternRef", "ProfilesApi"]


@dataclass(frozen=True)
class InternRef:
    id: int
    user_id: int
    first_names: str | None
    last_names: str | None
    skills: tuple[str, ...]
    reputation_score: float
    identity_verified: bool

    @property
    def full_name(self):
        return f"{self.first_names or ''} {self.last_names or ''}".strip()


@dataclass(frozen=True)
class CompanyRef:
    id: int
    user_id: int
    verified: bool


class ProfilesApi:
    def __init__(self, profile_repository):
        self._profiles = profile_repository

    def find_intern_by_user_id(self, user_id):
        return self._intern_ref(self._profiles.find_intern_by_user_id(user_id))

    def find_intern_by_id(self, intern_id):
        return self._intern_ref(self._profiles.find_intern_by_id(intern_id))

    def find_company_by_user_id(self, user_id):
        company = self._profiles.find_company_by_user_id(user_id)
        if company is None:
            return None
        return CompanyRef(id=company.id, user_id=company.user_id, verified=company.verified)

    @staticmethod
    def _intern_ref(intern):
        if intern is None:
            return None
        return InternRef(
            id=intern.id,
            user_id=intern.user_id,
            first_names=intern.first_names,
            last_names=intern.last_names,
            skills=tuple(intern.skills),
            reputation_score=intern.reputation_score,
            identity_verified=intern.identity_verified,
        )
