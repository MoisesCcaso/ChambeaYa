"""Public API of the recruitment context: the only thing other contexts may use from it."""

from dataclasses import dataclass

from recruitment.domain.job_application import JobApplication
from recruitment.domain.job_posting import JobPosting
from recruitment.messages import JOB_APPLICATION_NOT_FOUND
from shared.errors import NotFoundError

__all__ = ["JobApplicationRef", "JobPostingRef", "RecruitmentApi"]


@dataclass(frozen=True)
class JobPostingRef:
    id: int
    company_id: int
    title: str
    description: str
    status: str
    required_skills: tuple[str, ...]
    benefits: tuple[str, ...]


@dataclass(frozen=True)
class JobApplicationRef:
    id: int
    job_posting_id: int
    intern_id: int
    status: str
    internship_started: bool = False

    @property
    def is_selected(self) -> bool:
        return self.status == JobApplication.STATUS_SELECTED


class RecruitmentApi:
    def __init__(self, job_posting_repository, job_application_repository):
        self._job_postings = job_posting_repository
        self._job_applications = job_application_repository

    def find_job_posting(self, job_posting_id):
        return self._job_posting_ref(self._job_postings.find_by_id(job_posting_id))

    def find_job_application(self, job_application_id):
        return self._job_application_ref(self._job_applications.find_by_id(job_application_id))

    def list_published_job_postings(self):
        """Only the published job postings; the filter runs in SQL."""
        return [self._job_posting_ref(posting) for posting in self._job_postings.find_published()]

    def mark_internship_started(self, job_application_id):
        """Called by internships so recruitment can lock the decision on the application."""
        job_application = self._job_applications.find_by_id(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        job_application.mark_internship_started()
        self._job_applications.save(job_application)

    @staticmethod
    def _job_posting_ref(posting):
        if posting is None:
            return None
        return JobPostingRef(
            id=posting.id,
            company_id=posting.company_id,
            title=posting.title,
            description=posting.description,
            status=posting.status,
            required_skills=tuple(posting.required_skills),
            benefits=tuple(posting.benefits),
        )

    @staticmethod
    def _job_application_ref(application):
        if application is None:
            return None
        return JobApplicationRef(
            id=application.id,
            job_posting_id=application.job_posting_id,
            intern_id=application.intern_id,
            status=application.status,
            internship_started=application.internship_started,
        )
