from types import SimpleNamespace

import pytest

from profiles.api import CompanyRef, InternRef, ProfilesApi


class ProfilesRepositoryStub:
    def find_intern_by_user_id(self, user_id):
        return SimpleNamespace(
            id=3,
            user_id=user_id,
            first_names="Ana",
            last_names="Quispe",
            skills=["Python"],
            reputation_score=45.0,
            identity_verified=True,
            dni="12345678",
        )

    find_intern_by_id = find_intern_by_user_id

    def find_company_by_user_id(self, user_id):
        return SimpleNamespace(
            id=8, user_id=user_id, verified=True, legal_name="Acme", ruc="20100000000"
        )


def test_given_profile_entities_when_requested_through_api_then_only_immutable_refs_leave_context():
    api = ProfilesApi(ProfilesRepositoryStub())

    intern = api.find_intern_by_user_id(12)
    company = api.find_company_by_user_id(14)

    assert intern == InternRef(
        id=3,
        user_id=12,
        first_names="Ana",
        last_names="Quispe",
        skills=("Python",),
        reputation_score=45.0,
        identity_verified=True,
    )
    assert intern.full_name == "Ana Quispe"
    assert company == CompanyRef(id=8, user_id=14, verified=True)
    assert not hasattr(intern, "dni")
    assert not hasattr(company, "legal_name")
    with pytest.raises(AttributeError):
        intern.id = 99
