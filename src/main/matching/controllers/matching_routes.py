from flask import Blueprint, jsonify, g

from bootstrap.auth import auth_required
from bootstrap.dependencies import container
from matching.messages import NOT_AUTHENTICATED


matching_bp = Blueprint("matching", __name__, url_prefix="/matching")


def build_matching_service():
    return container.get_matching_service()


def serialize_result(result):
    return {
        "practicante_id": result.intern_id,
        "convocatoria_id": result.job_posting_id,
        "score_compatibilidad": round(result.compatibility_score, 2),
        "es_compatible": result.is_compatible(),
        "habilidades_coincidentes": result.suggestion.matched_skills,
        "convocatoria": {
            "id": result.job_posting.id,
            "titulo": result.job_posting.title,
            "descripcion": result.job_posting.description,
            "beneficios": result.job_posting.benefits,
        } if result.job_posting else None,
    }


@matching_bp.get("/sugerencias")
@auth_required
def suggest_job_postings():
    """GET /matching/sugerencias — Suggested job postings for the intern."""
    user_id = g.usuario_id

    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    results = build_matching_service().suggest_job_postings(user_id)

    return jsonify([serialize_result(r) for r in results]), 200


@matching_bp.post("/calcular")
@auth_required
def calculate_match():
    """POST /matching/calcular — Calculate and store the intern's matches."""
    user_id = g.usuario_id

    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    results = build_matching_service().calculate_for_intern(user_id)
    data = [serialize_result(r) for r in results]

    return jsonify(data), 200
