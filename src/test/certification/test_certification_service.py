"""I-20 - Tests for the certification application service (autospec doubles).

Code under test: certification/application/certification_application_service.py
"""
import unittest
from types import SimpleNamespace
from unittest.mock import create_autospec

from certification.application.certification_application_service import CertificationApplicationService
from certification.domain.certificate import Certificate
from certification.domain.i_certificate_renderer import ICertificateRenderer
from certification.domain.i_certificate_repository import ICertificateRepository
from certification.domain.pdf_file import PdfFile
from certification.domain.qr_code import QrCode
from recruitment.api import RecruitmentApi
from profiles.api import ProfilesApi
from internships.api import InternshipsApi
from internships.api import InternshipRef
from shared.errors import ConflictError, ForbiddenError, NotFoundError

COMPANY_USER_ID = 100
COMPANY_ID = 10
INTERNSHIP_ID = 7


class TestCertificationService(unittest.TestCase):
    def setUp(self):
        self.certificates = create_autospec(ICertificateRepository, instance=True)
        self.internships = create_autospec(InternshipsApi, instance=True)
        self.recruitment = create_autospec(RecruitmentApi, instance=True)
        self.profiles = create_autospec(ProfilesApi, instance=True)
        self.renderer = create_autospec(ICertificateRenderer, instance=True)
        self.service = CertificationApplicationService(
            certificate_repository=self.certificates,
            internships=self.internships,
            recruitment=self.recruitment,
            profiles=self.profiles,
            renderer=self.renderer,
        )

        self.internship = InternshipRef(
            id=INTERNSHIP_ID, job_application_id=20, intern_id=30,
            status=InternshipRef.STATUS_FINISHED, has_approved_evaluation=True,
        )
        self.job_application = SimpleNamespace(id=20, job_posting_id=40)
        self.job_posting = SimpleNamespace(id=40, company_id=COMPANY_ID, title="Practicas QA")
        self.intern = SimpleNamespace(id=30, first_names="Ana", last_names="Quispe")

        self.company = SimpleNamespace(id=COMPANY_ID, user_id=COMPANY_USER_ID)
        self.internships.find_internship.return_value = self.internship
        self.recruitment.find_job_application.return_value = self.job_application
        self.recruitment.find_job_posting.return_value = self.job_posting
        self.profiles.find_company_by_user_id.return_value = self.company
        self.profiles.find_intern_by_id.return_value = self.intern
        self.certificates.find_by_internship_id.return_value = None
        self.certificates.save.side_effect = lambda certificate: certificate

    # ---- issue_certificate ----
    def test_returns_existing_certificate_with_false(self):
        existing = Certificate(id=1, internship_id=INTERNSHIP_ID)
        self.certificates.find_by_internship_id.return_value = existing

        result = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

        self.assertEqual((existing, False), result)
        self.certificates.save.assert_not_called()

    def test_saves_new_certificate_and_returns_tuple_with_true(self):
        certificate, created = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

        self.assertTrue(created)
        self.assertEqual(INTERNSHIP_ID, certificate.internship_id)
        self.assertIn("Ana Quispe", certificate.document.content)
        self.internships.find_internship.assert_called_once_with(INTERNSHIP_ID)
        self.recruitment.find_job_application.assert_called_once_with(20)
        self.recruitment.find_job_posting.assert_called_once_with(40)
        self.profiles.find_intern_by_id.assert_called_once_with(30)
        self.certificates.find_by_internship_id.assert_called_once_with(INTERNSHIP_ID)
        self.certificates.save.assert_called_once_with(certificate)

    def test_issue_certificate_and_notify_the_intern(self):
        from shared.domain_events import CertificateIssued

        mock_bus = unittest.mock.Mock()
        self.service.event_bus = mock_bus

        certificate, created = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

        self.assertTrue(created)
        mock_bus.publish.assert_called_once_with(
            CertificateIssued(internship_id=INTERNSHIP_ID, intern_id=self.intern.id)
        )

    def test_issue_certificate_tolerates_notification_failure(self):
        from shared.domain_events import CertificateIssued, InMemoryEventBus

        bus = InMemoryEventBus()
        failing_handler = unittest.mock.Mock(side_effect=RuntimeError("SMTP Error"))
        bus.subscribe(CertificateIssued, failing_handler)
        self.service.event_bus = bus

        certificate, created = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

        self.assertTrue(created)
        self.assertEqual(INTERNSHIP_ID, certificate.internship_id)
        failing_handler.assert_called_once()

    def test_missing_internship_raises(self):
        self.internships.find_internship.return_value = None
        with self.assertRaisesRegex(ValueError, "Práctica no encontrada"):
            self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        self.certificates.save.assert_not_called()

    def test_missing_job_application_raises(self):
        self.recruitment.find_job_application.return_value = None
        with self.assertRaisesRegex(ValueError, "Postulación no encontrada"):
            self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

    def test_missing_job_posting_raises(self):
        self.recruitment.find_job_posting.return_value = None
        with self.assertRaisesRegex(ValueError, "Convocatoria no encontrada"):
            self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

    def test_foreign_company_cannot_issue(self):
        self.profiles.find_company_by_user_id.return_value = SimpleNamespace(id=999)
        with self.assertRaisesRegex(ValueError, "no pertenece"):
            self.service.issue_certificate(999, INTERNSHIP_ID)
        self.certificates.save.assert_not_called()

    def test_bdd_issue_certificate_rejects_user_without_company(self):
        # Dado un usuario autenticado sin perfil de empresa
        self.profiles.find_company_by_user_id.return_value = None

        # Cuando intenta emitir un certificado
        with self.assertRaisesRegex(ForbiddenError, "Empresa no encontrada"):
            self.service.issue_certificate(COMPANY_USER_ID, INTERNSHIP_ID)

        # Entonces no se consulta la práctica ni se guarda ningún certificado
        self.internships.find_internship.assert_not_called()
        self.certificates.save.assert_not_called()

    def test_missing_intern_raises(self):
        self.profiles.find_intern_by_id.return_value = None
        with self.assertRaisesRegex(ValueError, "Practicante no encontrado"):
            self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)

    def test_unfinished_internship_is_neither_certified_nor_saved(self):
        self.internship = InternshipRef(
            id=INTERNSHIP_ID, job_application_id=20, intern_id=30,
            status="EN_CURSO", has_approved_evaluation=True,
        )
        self.internships.find_internship.return_value = self.internship
        with self.assertRaises(ValueError):
            self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        self.certificates.save.assert_not_called()

    # ---- verify_certificate ----
    def test_verifies_valid_certificate(self):
        certificate, _ = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        self.certificates.find_by_code.return_value = certificate

        valid = self.service.verify_certificate(certificate.qr_code.value)

        self.assertTrue(valid)
        self.certificates.find_by_code.assert_called_once_with(certificate.qr_code.value)

    def test_verification_fails_if_the_pdf_was_tampered(self):
        certificate, _ = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        certificate.document.content = "contenido adulterado"
        self.certificates.find_by_code.return_value = certificate

        self.assertFalse(self.service.verify_certificate(certificate.qr_code.value))

    def test_verification_fails_without_document(self):
        certificate, _ = self.service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        certificate.document = None
        self.certificates.find_by_code.return_value = certificate

        self.assertFalse(self.service.verify_certificate(certificate.qr_code.value))

    def test_verifying_missing_code_raises(self):
        self.certificates.find_by_code.return_value = None
        with self.assertRaisesRegex(ValueError, "Certificado no encontrado"):
            self.service.verify_certificate("CERT-0-xxxxxxxx")

    # ---- find_by_internship_id ----
    def test_find_by_internship_id_delegates_to_the_repository(self):
        existing = Certificate(id=1, internship_id=INTERNSHIP_ID)
        self.certificates.find_by_internship_id.return_value = existing

        self.assertIs(existing, self.service.find_by_internship_id(INTERNSHIP_ID))
        self.certificates.find_by_internship_id.assert_called_once_with(INTERNSHIP_ID)

    # ---- required repositories ----
    def test_without_repositories_raises_runtime_error(self):
        service = CertificationApplicationService()
        with self.assertRaises(RuntimeError):
            service.issue_certificate(COMPANY_ID, INTERNSHIP_ID)
        with self.assertRaises(RuntimeError):
            service.verify_certificate("X")
        with self.assertRaises(RuntimeError):
            service.find_by_internship_id(INTERNSHIP_ID)

    def test_a_single_missing_repository_raises_runtime_error(self):
        service = CertificationApplicationService(
            certificate_repository=self.certificates,
            internships=self.internships,
            recruitment=self.recruitment,
            profiles=None,
        )
        with self.assertRaises(RuntimeError):
            service.find_by_internship_id(INTERNSHIP_ID)

    # ---- BDD: download_pdf & qr_image ----
    def test_bdd_download_pdf_verifies_access_integrity_and_renders(self):
        # Dado un usuario autorizado y un certificado íntegro con documento PDF
        doc = PdfFile.create("Contenido oficial del certificado", f"/certificados/practica/{INTERNSHIP_ID}/pdf")
        certificate = Certificate(
            id=1,
            internship_id=INTERNSHIP_ID,
            qr_code=QrCode(value="CERT-7-abc", verification_url="/verificar/CERT-7-abc", integrity_hash="h"),
            document=doc,
        )
        self.certificates.find_by_internship_id.return_value = certificate
        self.renderer.render_pdf.return_value = b"%PDF-rendered"

        # Cuando descarga el PDF del certificado
        result = self.service.download_pdf(user_id=10, internship_id=INTERNSHIP_ID)

        # Entonces valida acceso a la práctica, verifica integridad y delega al renderer
        self.internships.get_for_user.assert_called_once_with(10, INTERNSHIP_ID)
        self.certificates.find_by_internship_id.assert_called_once_with(INTERNSHIP_ID)
        self.renderer.render_pdf.assert_called_once_with(certificate)
        self.assertEqual(b"%PDF-rendered", result)

    def test_bdd_download_pdf_raises_not_found_when_missing(self):
        # Dado que no existe certificado emitido para la práctica
        self.certificates.find_by_internship_id.return_value = None

        # Cuando intenta descargar el PDF
        with self.assertRaisesRegex(NotFoundError, "Certificado no encontrado"):
            self.service.download_pdf(user_id=10, internship_id=INTERNSHIP_ID)

        # Entonces no se invoca el renderer
        self.renderer.render_pdf.assert_not_called()

    def test_bdd_download_pdf_raises_conflict_when_integrity_fails(self):
        # Dado un certificado cuyo contenido fue alterado
        doc = PdfFile.create("Contenido original", f"/certificados/practica/{INTERNSHIP_ID}/pdf")
        doc.content = "Contenido adulterado"
        certificate = Certificate(id=1, internship_id=INTERNSHIP_ID, document=doc)
        self.certificates.find_by_internship_id.return_value = certificate

        # Cuando intenta descargar el PDF
        with self.assertRaisesRegex(ConflictError, "perdió su integridad"):
            self.service.download_pdf(user_id=10, internship_id=INTERNSHIP_ID)

        # Entonces rechaza la descarga y no renderiza
        self.renderer.render_pdf.assert_not_called()

    def test_bdd_qr_image_renders_when_certificate_exists(self):
        # Dado un certificado válido con código QR
        certificate = Certificate(
            id=1,
            internship_id=INTERNSHIP_ID,
            qr_code=QrCode(value="CERT-7-abc", verification_url="/verificar/CERT-7-abc", integrity_hash="h"),
        )
        self.certificates.find_by_code.return_value = certificate
        self.renderer.render_qr.return_value = b"\x89PNG-rendered"

        # Cuando solicita la imagen QR
        result = self.service.qr_image("CERT-7-abc", "http://cliente.test/verificar-certificado?codigo=CERT-7-abc")

        # Entonces consulta por código y delega al renderer
        self.certificates.find_by_code.assert_called_once_with("CERT-7-abc")
        self.renderer.render_qr.assert_called_once_with(
            "http://cliente.test/verificar-certificado?codigo=CERT-7-abc"
        )
        self.assertEqual(b"\x89PNG-rendered", result)

    def test_bdd_qr_image_raises_not_found_when_missing(self):
        # Dado un código QR inexistente
        self.certificates.find_by_code.return_value = None

        # Cuando solicita la imagen QR
        with self.assertRaisesRegex(NotFoundError, "Certificado no encontrado"):
            self.service.qr_image("NO-EXISTE", "http://cliente.test/verificar-certificado?codigo=NO-EXISTE")

        # Entonces no se invoca el renderer
        self.renderer.render_qr.assert_not_called()


if __name__ == "__main__":
    unittest.main()
