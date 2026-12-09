"""Public API of the recruitment context: the only thing other contexts may use from it."""

from dataclasses import dataclass

from recruitment.domain.job_application import JobApplication
from recruitment.domain.job_posting import JobPosting

__all__ = ["JobApplicationRef", "JobPostingRef", "RecruitmentApi"]


@dataclass(frozen=True)
class JobPostingRef:
    STATUS_PUBLISHED = JobPosting.STATUS_PUBLISHED

    id: int
    company_id: int
    title: str
    description: str
    status: str
    required_skills: tuple[str, ...]
    benefits: tuple[str, ...]


@dataclass(frozen=True)
class JobApplicationRef:
    STATUS_SELECTED = JobApplication.STATUS_SELECTED

    id: int
    job_posting_id: int
    intern_id: int
    status: str


class RecruitmentApi:
    def __init__(self, job_posting_repository, job_application_repository):
        self._job_postings = job_posting_repository
        self._job_applications = job_application_repository

    def find_job_posting(self, job_posting_id):
        return self._job_posting_ref(self._job_postings.find_by_id(job_posting_id))

    def find_job_application(self, job_application_id):
        return self._job_application_ref(self._job_applications.find_by_id(job_application_id))

    def list_job_postings(self):
        return [self._job_posting_ref(posting) for posting in self._job_postings.find_all()]

    def job_application_ids_for_company(self, company_id):
        # shortcut: one query per job posting; add a joined repository query if companies get many postings.
        return [
            job_application.id
            for job_posting in self._job_postings.find_by_company_id(company_id)
            for job_application in self._job_applications.find_by_job_posting_id(job_posting.id)
        ]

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
        )
