from certification.domain.certifiable_internship import CertifiableInternship
from certification.domain.certification_domain_service import CertificationDomainService
from internships.api import InternshipRef
from certification.messages import (
    CERTIFICATE_NOT_FOUND,
    COMPANY_NOT_FOUND,
    JOB_APPLICATION_NOT_FOUND,
    JOB_POSTING_NOT_FOUND,
)
from shared.domain_events import CertificateIssued
from shared.errors import ConflictError, ForbiddenError, NotFoundError

class CertificationApplicationService:
    def __init__(
        self,
        certificate_repository,
        internships,
        recruitment,
        profiles,
        event_bus=None,
        renderer=None,
    ):
        self.certificate_repository = certificate_repository
        self.internships = internships
        self.recruitment = recruitment
        self.profiles = profiles
        self.event_bus = event_bus
        self.renderer = renderer

    def issue_certificate(self, user_id, internship_id):
        company = self._require_company(user_id)

        internship = self.internships.find_internship(internship_id)
        if internship is None:
            raise NotFoundError("Práctica no encontrada")
        if internship.company_id != company.id:
            raise ForbiddenError("La práctica no pertenece a una convocatoria de esta empresa")

        job_application = self.recruitment.find_job_application(internship.job_application_id)
        if job_application is None:
            raise NotFoundError(JOB_APPLICATION_NOT_FOUND)

        job_posting = self.recruitment.find_job_posting(job_application.job_posting_id)
        if job_posting is None:
            raise NotFoundError(JOB_POSTING_NOT_FOUND)

        intern = self.profiles.find_intern_by_id(internship.intern_id)
        if intern is None:
            raise NotFoundError("Practicante no encontrado")

        existing = self.certificate_repository.find_by_internship_id(internship_id)
        if existing is not None:
            return existing, False

        # Anticorruption layer: translate the other contexts' DTOs into certification's own model.
        certificate = CertificationDomainService().generate_certificate(
            CertifiableInternship(
                id=internship.id,
                finished=internship.status == InternshipRef.STATUS_FINISHED,
                approved=internship.has_approved_evaluation,
                intern_name=intern.full_name,
                job_title=job_posting.title,
            )
        )
        saved = self.certificate_repository.save(certificate)
        if self.event_bus is not None:
            self.event_bus.publish(
                CertificateIssued(internship_id=internship_id, intern_id=intern.id)
            )
        return saved, True

    def verify_certificate(self, qr_code_value):
        certificate = self.certificate_repository.find_by_code(qr_code_value)
        if certificate is None:
            raise NotFoundError("Certificado no encontrado")

        qr_valid = certificate.verify_qr(qr_code_value)
        document_valid = (
            certificate.document is not None
            and certificate.verify_integrity(certificate.document.content)
        )
        return qr_valid and document_valid

    def find_by_internship_id(self, internship_id):
        return self.certificate_repository.find_by_internship_id(internship_id)

    def download_pdf(self, user_id, internship_id):
        self._require_renderer()
        self.internships.get_for_user(user_id, internship_id)

        certificate = self.certificate_repository.find_by_internship_id(internship_id)
        if certificate is None or certificate.document is None:
            raise NotFoundError(CERTIFICATE_NOT_FOUND)
        if not certificate.verify_integrity(certificate.document.content):
            raise ConflictError("El certificado perdió su integridad")

        return self.renderer.render_pdf(certificate)

    def qr_image(self, qr_code_value, verification_url):
        self._require_renderer()

        certificate = self.certificate_repository.find_by_code(qr_code_value)
        if certificate is None or certificate.qr_code is None:
            raise NotFoundError(CERTIFICATE_NOT_FOUND)

        return self.renderer.render_qr(verification_url)

    def _require_renderer(self):
        if self.renderer is None:
            raise RuntimeError("CertificationApplicationService requires a certificate renderer")

    def _require_company(self, user_id):
        company = self.profiles.find_company_by_user_id(user_id)
        if company is None:
            raise ForbiddenError(COMPANY_NOT_FOUND)
        return company


