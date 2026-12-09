from types import SimpleNamespace

import pytest

from internships.api import InternshipRef, InternshipsApi
from internships.domain.internship import Internship


class InternshipRepositoryStub:
    def __init__(self, internship):
        self.internship = internship

    def find_by_id(self, internship_id):
        return self.internship if self.internship.id == internship_id else None

    def find_by_job_application_id(self, job_application_id):
        if self.internship.job_application_id == job_application_id:
            return self.internship
        return None


def test_given_internship_when_requested_through_api_then_only_immutable_reference_leaves_context():
    internship = Internship.start(job_application_id=7, intern_id=3)
    internship.id = 11
    internship.evaluations.append(SimpleNamespace(is_approved=lambda: True))
    api = InternshipsApi(InternshipRepositoryStub(internship), internship_service=None)

    reference = api.find_internship(11)

    assert reference == InternshipRef(
        id=11,
        job_application_id=7,
        intern_id=3,
        status=Internship.STATUS_IN_PROGRESS,
        has_approved_evaluation=True,
    )
    assert not hasattr(reference, "finish")
    assert not hasattr(reference, "evaluations")
    with pytest.raises(AttributeError):
        reference.status = Internship.STATUS_FINISHED
