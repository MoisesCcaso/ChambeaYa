from urllib.parse import quote

from flask import Blueprint, current_app, jsonify, send_file, g

from bootstrap.auth import auth_required
from bootstrap.dependencies import container
from certification.messages import CERTIFICATE_NOT_FOUND, NOT_AUTHENTICATED


certificate_bp = Blueprint("certificado", __name__, url_prefix="/certificados")


def build_certification_service():
    return container.get_certification_service()


def build_verification_url(code):
    # Plain string, not url_for: the verification view is served by the client app.
    return f"{current_app.config['APP_URL'].rstrip('/')}/verificar-certificado?codigo={quote(code)}"


def serialize_certificate(certificate):
    return {
        "id": certificate.id,
        "practica_id": certificate.internship_id,
        "codigo_qr": {
            "valor": certificate.qr_code.value,
            "url_verificacion": (
                certificate.qr_code.verification_url
                or f"/certificados/verificar/{certificate.qr_code.value}"
            ),
            "imagen_url": f"/certificados/{certificate.qr_code.value}/qr",
        } if certificate.qr_code else None,
        "documento": {
            "url": (
                certificate.document.url
                or f"/certificados/practica/{certificate.internship_id}/pdf"
            ),
        } if certificate.document else None,
    }


def get_authenticated_user_id():
    return g.usuario_id


@certificate_bp.post("/<int:internship_id>/emitir")
@auth_required
def issue_certificate_route(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    certificate, created = build_certification_service().issue_certificate(
        user_id, internship_id
    )

    return jsonify(serialize_certificate(certificate)), 201 if created else 200


@certificate_bp.get("/verificar/<qr_code_value>")
def verify_certificate_route(qr_code_value):
    is_valid = build_certification_service().verify_certificate(qr_code_value)

    return jsonify({"codigo_qr_valor": qr_code_value, "valido": is_valid}), 200


@certificate_bp.get("/practica/<int:internship_id>")
@auth_required
def get_certificate_by_internship(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    container.get_internships_api().get_for_user(user_id, internship_id)
    certificate = build_certification_service().find_by_internship_id(internship_id)
    if certificate is None:
        return jsonify({"error": CERTIFICATE_NOT_FOUND}), 404
    return jsonify(serialize_certificate(certificate)), 200


@certificate_bp.get("/practica/<int:internship_id>/pdf")
@auth_required
def download_certificate_pdf(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    pdf_buffer = build_certification_service().download_pdf(user_id, internship_id)
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"certificado-practica-{internship_id}.pdf",
    )


@certificate_bp.get("/<qr_code_value>/qr")
def download_certificate_qr(qr_code_value):
    qr_buffer = build_certification_service().qr_image(
        qr_code_value, build_verification_url(qr_code_value)
    )
    return send_file(qr_buffer, mimetype="image/png")
