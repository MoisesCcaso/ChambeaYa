import unittest
from types import SimpleNamespace
from unittest.mock import create_autospec

from recruitment.api import JobApplicationRef, JobPostingRef, RecruitmentApi
from recruitment.domain.job_application import JobApplication
from recruitment.domain.job_posting import JobPosting
from recruitment.domain.i_job_application_repository import IJobApplicationRepository
from recruitment.domain.i_job_posting_repository import IJobPostingRepository


class TestRecruitmentApi(unittest.TestCase):
    def test_given_recruitment_entities_when_requested_through_api_then_refs_are_immutable_and_narrow(self):
        postings = create_autospec(IJobPostingRepository, instance=True)
        applications = create_autospec(IJobApplicationRepository, instance=True)
        posting = JobPosting(
            id=4,
            company_id=9,
            title="QA",
            description="Descripción",
            status=JobPosting.STATUS_PUBLISHED,
            required_skills=["Python"],
            benefits=["Remoto"],
        )
        application = JobApplication(
            id=6,
            job_posting_id=4,
            intern_id=3,
            status=JobApplication.STATUS_SELECTED,
        )
        postings.find_by_id.return_value = posting
        applications.find_by_id.return_value = application
        api = RecruitmentApi(postings, applications)

        posting_ref = api.find_job_posting(4)
        application_ref = api.find_job_application(6)

        self.assertEqual(
            JobPostingRef(4, 9, "QA", "Descripción", "publicada", ("Python",), ("Remoto",)),
            posting_ref,
        )
        self.assertEqual(JobApplicationRef(6, 4, 3, "seleccionada"), application_ref)
        self.assertFalse(hasattr(posting_ref, "publish"))
        self.assertFalse(hasattr(application_ref, "select"))
        with self.assertRaises((AttributeError, TypeError)):
            posting_ref.title = "Otro"

    def test_job_application_ids_for_company_covers_every_posting_of_the_company(self):
        job_postings = create_autospec(IJobPostingRepository, instance=True)
        job_applications = create_autospec(IJobApplicationRepository, instance=True)
        job_postings.find_by_company_id.return_value = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
        job_applications.find_by_job_posting_id.side_effect = lambda posting_id: {
            1: [SimpleNamespace(id=10), SimpleNamespace(id=11)],
            2: [SimpleNamespace(id=20)],
        }[posting_id]

        ids = RecruitmentApi(job_postings, job_applications).job_application_ids_for_company(7)

        self.assertEqual([10, 11, 20], ids)
        job_postings.find_by_company_id.assert_called_once_with(7)
