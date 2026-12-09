"""Public API of the internships context: the only thing other contexts may use from it."""

from dataclasses import dataclass

from internships.domain.internship import Internship

__all__ = ["InternshipRef", "InternshipsApi"]


@dataclass(frozen=True)
class InternshipRef:
    STATUS_FINISHED = Internship.STATUS_FINISHED

    id: int
    job_application_id: int
    intern_id: int
    status: str
    has_approved_evaluation: bool


class InternshipsApi:
    def __init__(self, internship_repository, internship_service):
        self._internships = internship_repository
        self._service = internship_service

    def find_internship(self, internship_id):
        return self._internship_ref(self._internships.find_by_id(internship_id))

    def find_by_job_application_id(self, job_application_id):
        return self._internship_ref(
            self._internships.find_by_job_application_id(job_application_id)
        )

    def get_for_user(self, user_id, internship_id):
        """Returns the internship if the user may see it; raises NotFound/Forbidden otherwise."""
        return self._internship_ref(self._service.get_for_user(user_id, internship_id))

    @staticmethod
    def _internship_ref(internship):
        if internship is None:
            return None
        return InternshipRef(
            id=internship.id,
            job_application_id=internship.job_application_id,
            intern_id=internship.intern_id,
            status=internship.status,
            has_approved_evaluation=any(
                evaluation.is_approved() for evaluation in internship.evaluations
            ),
        )
