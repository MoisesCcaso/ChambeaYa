import unittest
from pathlib import Path

from certification.messages import (
    CERTIFICATE_NOT_FOUND,
    COMPANY_NOT_FOUND as CERTIFICATION_COMPANY_NOT_FOUND,
    JOB_APPLICATION_NOT_FOUND as CERTIFICATION_JOB_APPLICATION_NOT_FOUND,
    JOB_POSTING_NOT_FOUND as CERTIFICATION_JOB_POSTING_NOT_FOUND,
    NOT_AUTHENTICATED as CERTIFICATION_NOT_AUTHENTICATED,
)
from identity.messages import NOT_AUTHENTICATED as IDENTITY_NOT_AUTHENTICATED
from internships.messages import (
    COMPANY_NOT_FOUND as INTERNSHIP_COMPANY_NOT_FOUND,
    JOB_APPLICATION_NOT_FOUND as INTERNSHIP_JOB_APPLICATION_NOT_FOUND,
    JOB_POSTING_NOT_FOUND as INTERNSHIP_JOB_POSTING_NOT_FOUND,
    NOT_AUTHENTICATED as INTERNSHIP_NOT_AUTHENTICATED,
)
from matching.messages import NOT_AUTHENTICATED as MATCHING_NOT_AUTHENTICATED
from notifications.messages import NOT_AUTHENTICATED as NOTIFICATIONS_NOT_AUTHENTICATED
from profiles.messages import NOT_AUTHENTICATED as PROFILES_NOT_AUTHENTICATED
from recruitment.messages import (
    COMPANY_NOT_FOUND as RECRUITMENT_COMPANY_NOT_FOUND,
    JOB_APPLICATION_NOT_FOUND,
    JOB_POSTING_NOT_FOUND,
    NOT_AUTHENTICATED as RECRUITMENT_NOT_AUTHENTICATED,
)

MAIN_DIR = Path(__file__).resolve().parents[2] / "main"
SERVICES = sorted(MAIN_DIR.rglob("*_application_service.py"))


class TestContextMessages(unittest.TestCase):
    def test_dado_mensaje_convocatoria_cuando_recruitment_lo_lee_entonces_conserva_texto(self):
        self.assertEqual(JOB_POSTING_NOT_FOUND, "Convocatoria no encontrada")

    def test_dado_mensaje_postulacion_cuando_tres_contextos_lo_usan_entonces_conserva_texto(self):
        self.assertEqual(JOB_APPLICATION_NOT_FOUND, "Postulación no encontrada")
        self.assertEqual(INTERNSHIP_JOB_APPLICATION_NOT_FOUND, JOB_APPLICATION_NOT_FOUND)
        self.assertEqual(CERTIFICATION_JOB_APPLICATION_NOT_FOUND, JOB_APPLICATION_NOT_FOUND)

    def test_dado_mensaje_empresa_cuando_tres_contextos_lo_usan_entonces_conserva_texto(self):
        expected = "Empresa no encontrada para este usuario"
        self.assertEqual(RECRUITMENT_COMPANY_NOT_FOUND, expected)
        self.assertEqual(INTERNSHIP_COMPANY_NOT_FOUND, expected)
        self.assertEqual(CERTIFICATION_COMPANY_NOT_FOUND, expected)

    def test_dado_mensajes_http_cuando_cada_contexto_los_usa_entonces_conserva_propiedad(self):
        messages = (
            IDENTITY_NOT_AUTHENTICATED,
            PROFILES_NOT_AUTHENTICATED,
            RECRUITMENT_NOT_AUTHENTICATED,
            INTERNSHIP_NOT_AUTHENTICATED,
            CERTIFICATION_NOT_AUTHENTICATED,
            MATCHING_NOT_AUTHENTICATED,
            NOTIFICATIONS_NOT_AUTHENTICATED,
        )
        self.assertEqual(set(messages), {"No autenticado"})
        self.assertEqual(CERTIFICATE_NOT_FOUND, "Certificado no encontrado")
        self.assertEqual(CERTIFICATION_JOB_POSTING_NOT_FOUND, JOB_POSTING_NOT_FOUND)
        self.assertEqual(INTERNSHIP_JOB_POSTING_NOT_FOUND, JOB_POSTING_NOT_FOUND)

    def test_dado_shared_cuando_se_revisan_mensajes_entonces_no_contiene_modulos_contextuales(self):
        self.assertFalse((MAIN_DIR / "shared" / "error_messages.py").exists())
        self.assertFalse((MAIN_DIR / "shared" / "http_messages.py").exists())

    def test_dado_servicio_cuando_usa_mensajes_entonces_no_repite_literal(self):
        for name in SERVICES:
            with self.subTest(service=name.name):
                source = name.read_text(encoding="utf-8")
                self.assertNotIn('"Postulación no encontrada"', source)
