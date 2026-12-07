import unittest

from certification.domain.certificate import Certificate
from certification.domain.i_certificate_renderer import ICertificateRenderer
from certification.domain.pdf_file import PdfFile
from certification.domain.qr_code import QrCode
from certification.infrastructure.reportlab_qr_certificate_renderer import ReportLabQrCertificateRenderer


class TestReportLabQrCertificateRenderer(unittest.TestCase):
    def setUp(self):
        self.renderer = ReportLabQrCertificateRenderer()

    def test_implements_certificate_renderer_port(self):
        self.assertIsInstance(self.renderer, ICertificateRenderer)

    def test_bdd_render_pdf_generates_valid_pdf_stream(self):
        # Dado un certificado con documento y código QR
        certificate = Certificate(
            id=1,
            internship_id=7,
            qr_code=QrCode(value="CERT-7-abc", verification_url="/verificar/CERT-7-abc", integrity_hash="h"),
            document=PdfFile.create("Certificado para Ana Quispe", "/certificados/practica/7/pdf"),
        )

        # Cuando se renderiza el PDF
        pdf_stream = self.renderer.render_pdf(certificate)
        content = pdf_stream.read()

        # Entonces genera un binario PDF válido desde la posición 0
        self.assertTrue(content.startswith(b"%PDF-"))

    def test_bdd_render_qr_generates_valid_png_stream(self):
        # Dado una URL de verificación pública
        url = "http://cliente.test/verificar-certificado?codigo=CERT-7-abc"

        # Cuando se renderiza la imagen QR
        qr_stream = self.renderer.render_qr(url)
        content = qr_stream.read()

        # Entonces genera un binario PNG válido desde la posición 0
        self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
