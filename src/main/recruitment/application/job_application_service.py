from typing import Final

from recruitment.domain.job_posting import JobPosting
from recruitment.domain.job_application import JobApplication
from shared.error_messages import JOB_POSTING_NOT_FOUND, JOB_APPLICATION_NOT_FOUND
from recruitment.application.dtos import CandidateDTO, JobApplicationDetailDTO
from shared.errors import ConflictError, ForbiddenError, NotFoundError
from shared.http_messages import COMPANY_NOT_FOUND

INTERN_PROFILE_NOT_FOUND: Final = "Perfil de practicante no encontrado"


class JobApplicationService:
    def __init__(
        self,
        job_application_repository=None,
        job_posting_repository=None,
        profiles=None,
        internships=None,
        notifications=None,
    ):
        self.job_application_repository = job_application_repository
        self.job_posting_repository = job_posting_repository
        self.profiles = profiles
        self.internships = internships
        self.notifications = notifications

    def apply(self, user_id, job_posting_id):
        self._require_repositories()
        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError(INTERN_PROFILE_NOT_FOUND)
        if not intern.first_names or not intern.last_names:
            raise ConflictError("Completa tus nombres y apellidos antes de postular")

        job_posting = self.job_posting_repository.find_by_id(job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.status != JobPosting.STATUS_PUBLISHED:
            raise ConflictError("Solo se puede postular a convocatorias publicadas")

        existing = self.job_application_repository.find_by_job_posting_and_intern(
            job_posting_id, intern.id
        )
        if existing is not None:
            if existing.status == JobApplication.STATUS_CANCELLED:
                existing.reactivate()
                return self.job_application_repository.save(existing)
            raise ConflictError("Ya existe una postulación para esta convocatoria")

        return self.job_application_repository.save(
            JobApplication(
                job_posting_id=job_posting_id,
                intern_id=intern.id,
            )
        )

    def list_for_intern(self, user_id):
        self._require_repositories()
        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError(INTERN_PROFILE_NOT_FOUND)
        return [
            JobApplicationDetailDTO(
                job_application,
                self.job_posting_repository.find_by_id(job_application.job_posting_id),
            )
            for job_application in self.job_application_repository.find_by_intern_id(
                intern.id
            )
        ]

    def list_for_job_posting(self, user_id, job_posting_id):
        self._require_repositories()
        company = self._require_company(user_id)
        self._require_owned_job_posting(company.id, job_posting_id)
        return [
            CandidateDTO(
                job_application,
                self.profiles.find_intern_by_id(job_application.intern_id),
                self.internships.find_by_job_application_id(job_application.id),
            )
            for job_application in self.job_application_repository.find_by_job_posting_id(
                job_posting_id
            )
        ]

    def select_candidate(self, user_id, job_application_id):
        self._require_repositories()
        company = self._require_company(user_id)
        job_application = self.job_application_repository.find_by_id(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        job_posting = self.job_posting_repository.find_by_id(job_application.job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.company_id != company.id:
            raise ForbiddenError("La convocatoria no pertenece a esta empresa")

        others = self.job_application_repository.find_by_job_posting_id(
            job_application.job_posting_id
        )
        for other in others:
            if (
                other.id != job_application.id
                and other.status == JobApplication.STATUS_SELECTED
                and self.internships.find_by_job_application_id(other.id) is not None
            ):
                raise ConflictError(
                    "No se puede cambiar al candidato porque la práctica seleccionada ya inició"
                )

        job_application.select()
        modified = [job_application]
        rejected_ones = []
        for other in others:
            if other.id == job_application.id:
                continue
            if other.status == JobApplication.STATUS_PENDING:
                other.reject()
                modified.append(other)
                rejected_ones.append(other)
            elif other.status == JobApplication.STATUS_SELECTED:
                other.reject_selected()
                modified.append(other)
                rejected_ones.append(other)
        saved_items = self.job_application_repository.save_all(modified)
        selected = saved_items[0]
        self._notify_selection(selected, rejected_ones)
        return selected


    def _notify_selection(self, selected, rejected_ones):
        self._notify_intern(
            selected.intern_id,
            "POSTULACION_SELECCIONADA",
            "Has sido seleccionado para una convocatoria",
            selected.id,
        )
        for rejected in rejected_ones:
            self._notify_intern(
                rejected.intern_id,
                "POSTULACION_RECHAZADA",
                "Tu postulación no fue seleccionada",
                rejected.id,
            )

    def _notify_intern(self, intern_id, notification_type, message, job_application_id):
        if self.notifications is None or self.profiles is None:
            return
        try:
            intern = self.profiles.find_intern_by_id(intern_id)
            if intern and getattr(intern, "user_id", None):
                self.notifications.notify(
                    recipient_user_id=intern.user_id,
                    notification_type=notification_type,
                    message=message,
                    metadata={"postulacion_id": job_application_id},
                )
        except Exception:
            pass

    def reject_candidate(self, user_id, job_application_id):
        self._require_repositories()
        company = self._require_company(user_id)
        job_application = self.job_application_repository.find_by_id(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        self._require_owned_job_posting(company.id, job_application.job_posting_id)
        job_application.reject()
        saved = self.job_application_repository.save(job_application)
        self._notify_intern(
            saved.intern_id,
            "POSTULACION_RECHAZADA",
            "Tu postulación no fue seleccionada",
            saved.id,
        )
        return saved

    def cancel(self, user_id, job_application_id):
        self._require_repositories()
        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError(INTERN_PROFILE_NOT_FOUND)
        job_application = self.job_application_repository.find_by_id(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        if job_application.intern_id != intern.id:
            raise ForbiddenError("La postulación no pertenece a este practicante")
        job_application.cancel()
        return self.job_application_repository.save(job_application)

    def reconsider_candidate(self, user_id, job_application_id):
        self._require_repositories()
        company = self._require_company(user_id)
        job_application = self.job_application_repository.find_by_id(job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)
        self._require_owned_job_posting(company.id, job_application.job_posting_id)
        if self.internships.find_by_job_application_id(job_application.id) is not None:
            raise ConflictError(
                "No se puede cambiar la decisión porque la práctica ya fue iniciada"
            )
        job_application.reconsider()
        saved = self.job_application_repository.save(job_application)
        self._notify_intern(
            saved.intern_id,
            "POSTULACION_RECONSIDERADA",
            "La empresa volvió a considerar tu postulación",
            saved.id,
        )
        return saved

    def _require_company(self, user_id):
        company = self.profiles.find_company_by_user_id(user_id)
        if company is None:
            raise ForbiddenError(COMPANY_NOT_FOUND)
        return company

    def _require_owned_job_posting(self, company_id, job_posting_id):
        job_posting = self.job_posting_repository.find_by_id(job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)
        if job_posting.company_id != company_id:
            raise ForbiddenError("La convocatoria no pertenece a esta empresa")
        return job_posting

    def _require_repositories(self):
        if (
            self.job_application_repository is None
            or self.job_posting_repository is None
            or self.profiles is None
            or self.internships is None
        ):
            raise RuntimeError("JobApplicationService requires all of its repositories")
