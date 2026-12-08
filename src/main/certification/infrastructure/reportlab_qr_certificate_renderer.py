from io import BytesIO

import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from certification.domain.i_certificate_renderer import ICertificateRenderer


class ReportLabQrCertificateRenderer(ICertificateRenderer):
    """Renders certificate PDF documents with ReportLab and QR codes with qrcode."""

    def render_pdf(self, certificate):
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        pdf.setTitle(f"Certificado de práctica {certificate.internship_id}")
        pdf.setFont("Helvetica-Bold", 20)
        pdf.drawCentredString(width / 2, height - 120, "CERTIFICADO DE PRÁCTICAS")
        pdf.setFont("Helvetica", 12)
        text = pdf.beginText(72, height - 190)
        content = certificate.document.content if certificate.document else ""
        for line in (content or "").splitlines() or [""]:
            text.textLine(line)
        text.textLine("")
        qr_value = certificate.qr_code.value if certificate.qr_code else ""
        text.textLine(f"Código de verificación: {qr_value}")
        pdf.drawText(text)
        pdf.save()
        buffer.seek(0)
        return buffer

    def render_qr(self, verification_url):
        buffer = BytesIO()
        image = qrcode.make(verification_url)
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
