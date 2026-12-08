from flask import Blueprint, jsonify, g

from bootstrap.auth import auth_required
from bootstrap.dependencies import container
from recruitment.messages import NOT_AUTHENTICATED


job_application_bp = Blueprint("postulacion", __name__, url_prefix="/postulaciones")


def build_job_application_service():
    return container.get_job_application_service()


def serialize_job_application(job_application):
    return {
        "id": job_application.id,
        "convocatoria_id": job_application.job_posting_id,
        "practicante_id": job_application.intern_id,
        "estado": job_application.status,
    }


def serialize_job_application_with_posting(job_application, job_posting):
    item = serialize_job_application(job_application)
    item["convocatoria"] = (
        {
            "id": job_posting.id,
            "titulo": job_posting.title,
            "estado": job_posting.status,
        }
        if job_posting
        else None
    )
    return item


def serialize_candidate(job_application, intern, internship):
    item = serialize_job_application(job_application)
    item["practicante"] = (
        {
            "id": intern.id,
            "nombres": intern.first_names,
            "apellidos": intern.last_names,
            "habilidades": intern.skills,
            "score_reputacion": intern.reputation_score,
            "identidad_verificada": intern.identity_verified,
        }
        if intern
        else None
    )
    item["practica_iniciada"] = internship is not None
    return item


def get_authenticated_user_id():
    return g.usuario_id


@job_application_bp.post("/convocatorias/<int:job_posting_id>")
@auth_required
def apply_to_job_posting(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    job_application = build_job_application_service().apply(user_id, job_posting_id)
    return jsonify(serialize_job_application(job_application)), 201


@job_application_bp.get("/me")
@auth_required
def list_my_job_applications():
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    results = build_job_application_service().list_for_intern(user_id)
    return jsonify([
        serialize_job_application_with_posting(r.job_application, r.job_posting)
        for r in results
    ]), 200


@job_application_bp.get("/convocatorias/<int:job_posting_id>")
@auth_required
def list_job_posting_applications(job_posting_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    results = build_job_application_service().list_for_job_posting(
        user_id, job_posting_id
    )
    return jsonify([
        serialize_candidate(r.job_application, r.intern, r.internship)
        for r in results
    ]), 200


@job_application_bp.post("/<int:job_application_id>/seleccionar")
@auth_required
def select_job_application(job_application_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    job_application = build_job_application_service().select_candidate(user_id, job_application_id)

    return jsonify(serialize_job_application(job_application)), 200


@job_application_bp.post("/<int:job_application_id>/rechazar")
@auth_required
def reject_job_application(job_application_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    job_application = build_job_application_service().reject_candidate(user_id, job_application_id)
    return jsonify(serialize_job_application(job_application)), 200


@job_application_bp.post("/<int:job_application_id>/cancelar")
@auth_required
def cancel_job_application(job_application_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    data = serialize_job_application(
        build_job_application_service().cancel(user_id, job_application_id)
    )
    return jsonify(data), 200


@job_application_bp.post("/<int:job_application_id>/reconsiderar")
@auth_required
def reconsider_job_application(job_application_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    data = serialize_job_application(
        build_job_application_service().reconsider_candidate(user_id, job_application_id)
    )
    return jsonify(data), 200
