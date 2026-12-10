from certification.domain.certificate import Certificate
from certification.domain.qr_code import QrCode
from shared.errors import ConflictError

class CertificationDomainService:
    def generate_certificate(self, internship):
        """Receives a CertifiableInternship: certification's own read model, not another context's."""
        if not internship.finished:
            raise ConflictError("Solo se puede certificar una práctica finalizada")
        if not internship.approved:
            raise ConflictError("La práctica no tiene una evaluación aprobada")

        content = (
            f"Se certifica que {internship.intern_name} "
            f"completó satisfactoriamente la práctica \"{internship.job_title}\"."
        )
        qr_code = QrCode.generate(internship.id)
        certificate = Certificate(internship_id=internship.id, qr_code=qr_code)
        certificate.generate_pdf(content)
        return certificate
