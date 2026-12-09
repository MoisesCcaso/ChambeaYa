from typing import Final

from recruitment.api import JobApplicationRef
from internships.domain.internship import Internship
from internships.messages import COMPANY_NOT_FOUND, JOB_APPLICATION_NOT_FOUND, JOB_POSTING_NOT_FOUND
from shared.domain_events import InternshipEvaluated
from shared.errors import ConflictError, ForbiddenError, NotFoundError

INTERNSHIP_NOT_FOUND: Final = "Práctica no encontrada"


class InternshipApplicationService:
    def __init__(self, internship_repository=None, profiles=None, recruitment=None, event_bus=None):
        self.internship_repository = internship_repository
        self.profiles = profiles
        self.recruitment = recruitment
        self.event_bus = event_bus

    def start_internship(self, user_id, job_application_id):
        self._require_repositories()
        company = self._require_company(user_id)
        job_application = self.recruitment.find_job_application(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        if job_application.status != JobApplicationRef.STATUS_SELECTED:
            raise ConflictError("La postulación debe estar seleccionada para iniciar la práctica")

        job_posting = self.recruitment.find_job_posting(job_application.job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.company_id != company.id:
            raise ForbiddenError("La postulación no pertenece a esta empresa")

        existing = self.internship_repository.find_by_job_application_id(job_application_id)
        if existing is not None:
            raise ConflictError("La práctica ya fue iniciada")

        internship = Internship.start(job_application_id, job_application.intern_id)
        return self.internship_repository.save(internship)

    def upload_deliverable(self, user_id, internship_id, file_name):
        self._require_repositories()
        internship = self._get_authorized_internship(user_id, internship_id)
        internship.upload_deliverable(file_name)
        return self.internship_repository.save(internship)

    def get_deliverables_history(self, user_id, internship_id):
        self._require_repositories()
        internship = self._get_visible_internship(user_id, internship_id)
        return internship.get_deliverables_history()

    def delete_deliverable(self, user_id, internship_id, deliverable_id):
        self._require_repositories()
        internship = self._get_authorized_internship(user_id, internship_id)
        removed = internship.remove_deliverable(deliverable_id)
        self.internship_repository.save(internship)
        return removed

    def evaluate(self, user_id, internship_id, score):
        self._require_repositories()
        company = self._require_company(user_id)
        internship = self.internship_repository.find_by_id(internship_id)
        if internship is None:
            raise NotFoundError(INTERNSHIP_NOT_FOUND)
        job_application = self.recruitment.find_job_application(internship.job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)

        job_posting = self.recruitment.find_job_posting(job_application.job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.company_id != company.id:
            raise ForbiddenError("La práctica no pertenece a una convocatoria de esta empresa")

        internship.register_evaluation(score)
        saved = self.internship_repository.save(internship)
        if self.event_bus is not None:
            self.event_bus.publish(
                InternshipEvaluated(internship_id=saved.id, intern_id=saved.intern_id)
            )
        return saved

    def get_evaluations_history(self, user_id, internship_id):
        self._require_repositories()
        internship = self._get_visible_internship(user_id, internship_id)
        return internship.get_evaluations_history()

    def delete_evaluation(self, user_id, internship_id, evaluation_id):
        self._require_repositories()
        company = self._require_company(user_id)
        internship = self.internship_repository.find_by_id(internship_id)
        if internship is None:
            raise NotFoundError(INTERNSHIP_NOT_FOUND)
        self._require_company_owner(company.id, internship)
        deleted = internship.remove_evaluation(evaluation_id)
        self.internship_repository.save(internship)
        return deleted

    def finish(self, user_id, internship_id):
        self._require_repositories()
        company = self._require_company(user_id)
        internship = self.internship_repository.find_by_id(internship_id)
        if internship is None:
            raise NotFoundError(INTERNSHIP_NOT_FOUND)
        self._require_company_owner(company.id, internship)

        internship.finish()
        return self.internship_repository.save(internship)

    def list_for_user(self, user_id):
        self._require_repositories()
        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is not None:
            return self.internship_repository.find_by_intern_id(intern.id)

        company = self.profiles.find_company_by_user_id(user_id)
        if company is None:
            raise NotFoundError("Perfil no encontrado")

        return self.internship_repository.find_by_job_application_ids(
            self.recruitment.job_application_ids_for_company(company.id)
        )

    def get_for_user(self, user_id, internship_id):
        self._require_repositories()
        return self._get_visible_internship(user_id, internship_id)

    def _get_authorized_internship(self, user_id, internship_id):
        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError("Perfil de practicante no encontrado")

        internship = self.internship_repository.find_by_id(internship_id)
        if internship is None:
            raise NotFoundError(INTERNSHIP_NOT_FOUND)

        if internship.intern_id != intern.id:
            raise ForbiddenError("No autorizado para acceder a esta práctica")

        return internship

    def _get_visible_internship(self, user_id, internship_id):
        internship = self.internship_repository.find_by_id(internship_id)
        if internship is None:
            raise NotFoundError(INTERNSHIP_NOT_FOUND)

        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is not None and internship.intern_id == intern.id:
            return internship

        company = self.profiles.find_company_by_user_id(user_id)
        if company is not None:
            self._require_company_owner(company.id, internship)
            return internship

        raise ForbiddenError("No autorizado para acceder a esta práctica")

    def _require_company_owner(self, company_id, internship):
        job_application = self.recruitment.find_job_application(internship.job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        job_posting = self.recruitment.find_job_posting(job_application.job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.company_id != company_id:
            raise ForbiddenError("La práctica no pertenece a esta empresa")
        return job_posting

    def _require_company(self, user_id):
        company = self.profiles.find_company_by_user_id(user_id)
        if company is None:
            raise ForbiddenError(COMPANY_NOT_FOUND)
        return company

    def _require_repositories(self):
        if any(
            repository is None
            for repository in (
                self.internship_repository,
                self.profiles,
                self.recruitment,
            )
        ):
            raise RuntimeError("InternshipApplicationService requires all of its repositories")
