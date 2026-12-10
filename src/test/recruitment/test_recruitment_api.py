import unittest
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
        self.assertTrue(application_ref.is_selected)
        self.assertFalse(application_ref.internship_started)
        self.assertFalse(hasattr(posting_ref, "publish"))
        self.assertFalse(hasattr(application_ref, "select"))
        with self.assertRaises((AttributeError, TypeError)):
            posting_ref.title = "Otro"

    def test_job_application_ref_is_selected_only_for_the_selected_status(self):
        for status, expected in (
            (JobApplication.STATUS_SELECTED, True),
            (JobApplication.STATUS_PENDING, False),
            (JobApplication.STATUS_REJECTED, False),
            (JobApplication.STATUS_CANCELLED, False),
        ):
            with self.subTest(status=status):
                self.assertEqual(expected, JobApplicationRef(1, 2, 3, status).is_selected)

    def test_lists_only_published_job_postings_from_the_sql_filter(self):
        postings = create_autospec(IJobPostingRepository, instance=True)
        applications = create_autospec(IJobApplicationRepository, instance=True)
        postings.find_published.return_value = [
            JobPosting(id=1, company_id=9, title="QA", status=JobPosting.STATUS_PUBLISHED)
        ]

        refs = RecruitmentApi(postings, applications).list_published_job_postings()

        self.assertEqual([1], [ref.id for ref in refs])
        postings.find_published.assert_called_once_with()
        postings.find_all.assert_not_called()

    def test_marks_the_internship_as_started_and_saves_the_application(self):
        postings = create_autospec(IJobPostingRepository, instance=True)
        applications = create_autospec(IJobApplicationRepository, instance=True)
        application = JobApplication(
            id=6, job_posting_id=4, intern_id=3, status=JobApplication.STATUS_SELECTED
        )
        applications.find_by_id.return_value = application

        RecruitmentApi(postings, applications).mark_internship_started(6)

        self.assertTrue(application.internship_started)
        applications.save.assert_called_once_with(application)

    def test_marking_a_missing_application_raises_not_found(self):
        postings = create_autospec(IJobPostingRepository, instance=True)
        applications = create_autospec(IJobApplicationRepository, instance=True)
        applications.find_by_id.return_value = None

        with self.assertRaisesRegex(ValueError, "Postulación no encontrada"):
            RecruitmentApi(postings, applications).mark_internship_started(99)
        applications.save.assert_not_called()
