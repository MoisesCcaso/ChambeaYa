from flask import Blueprint, jsonify, request, g

from shared.auth import auth_required
from shared.web import container
from recruitment.messages import NOT_AUTHENTICATED


job_posting_bp = Blueprint("convocatoria", __name__, url_prefix="/convocatorias")


def build_job_posting_service():
    return container.get_job_posting_service()


def serialize_job_posting(job_posting):
    return {
        "id": job_posting.id,
        "empresa_id": job_posting.company_id,
        "titulo": job_posting.title,
        "descripcion": job_posting.description,
        "estado": job_posting.status,
        "habilidades_requeridas": job_posting.required_skills,
        "beneficios": job_posting.benefits,
        "fecha_publicacion": (
            job_posting.published_at.isoformat()
            if job_posting.published_at
            else None
        ),
        "fecha_cierre": (
            job_posting.closing_date.isoformat()
            if job_posting.closing_date
            else None
        ),
    }


def get_authenticated_user_id():
    return g.usuario_id


@job_posting_bp.get("")
def list_job_postings():
    job_postings = build_job_posting_service().search(
        request.args.get("q"),
        "publicada",
        skill=request.args.get("habilidad"),
    )
    return jsonify([serialize_job_posting(item) for item in job_postings]), 200


@job_posting_bp.get("/mis")
@auth_required
def list_my_job_postings():
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_postings = build_job_posting_service().list_for_company(user_id)
    return jsonify([serialize_job_posting(item) for item in job_postings]), 200


@job_posting_bp.get("/<int:job_posting_id>")
@auth_required(optional=True)
def get_job_posting(job_posting_id):
    job_posting = build_job_posting_service().find_by_id(
        job_posting_id, viewer_user_id=get_authenticated_user_id()
    )
    return jsonify(serialize_job_posting(job_posting)), 200


@job_posting_bp.post("")
@auth_required
def create_job_posting():
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    payload = request.get_json(silent=True) or {}
    job_posting = build_job_posting_service().create_job_posting(user_id, payload)

    return jsonify(serialize_job_posting(job_posting)), 201

@job_posting_bp.post("/<int:job_posting_id>/publicar")
@auth_required
def publish_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    job_posting = build_job_posting_service().publish(user_id, job_posting_id)

    return jsonify(serialize_job_posting(job_posting)), 200


@job_posting_bp.put("/<int:job_posting_id>")
@auth_required
def update_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_posting = build_job_posting_service().update(
        user_id,
        job_posting_id,
        request.get_json(silent=True) or {},
    )
    return jsonify(serialize_job_posting(job_posting)), 200


@job_posting_bp.post("/<int:job_posting_id>/cerrar")
@auth_required
def close_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    job_posting = build_job_posting_service().close(user_id, job_posting_id)
    return jsonify(serialize_job_posting(job_posting)), 200


@job_posting_bp.post("/<int:job_posting_id>/reabrir")
@auth_required
def reopen_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_posting = build_job_posting_service().reopen(user_id, job_posting_id)
    return jsonify(serialize_job_posting(job_posting)), 200


@job_posting_bp.post("/<int:job_posting_id>/duplicar")
@auth_required
def duplicate_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_posting = build_job_posting_service().duplicate(user_id, job_posting_id)
    return jsonify(serialize_job_posting(job_posting)), 201


@job_posting_bp.delete("/<int:job_posting_id>")
@auth_required
def delete_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_posting = build_job_posting_service().delete(user_id, job_posting_id)
    return jsonify({"id": job_posting.id, "mensaje": "Convocatoria eliminada"}), 200
