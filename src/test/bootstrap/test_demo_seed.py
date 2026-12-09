"""BDD tests for issue #271 (D6): seed_demo_data via application services."""

import ast
from pathlib import Path

import pytest

from bootstrap.demo import (
    DEMO_COMPANY_EMAIL,
    DEMO_DELIVERABLE_NAME,
    DEMO_PRACTITIONER_EMAIL,
    seed_demo_data,
)
from bootstrap.dependencies import container
from shared.errors import DomainError


DEMO_FILE = Path(__file__).resolve().parents[2] / "main" / "bootstrap" / "demo.py"


def _imported_modules(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            modules.append(node.module)
    return modules


def test_bdd_demo_module_does_not_import_orm_models_or_database():
    """
    Dado el módulo bootstrap/demo.py encargado de sembrar datos de demostración,
    Cuando se inspeccionan sus importaciones mediante AST,
    Entonces no importa ningún modelo ORM (infrastructure.models) ni shared.database.
    """
    # Dado / Cuando
    imports = _imported_modules(DEMO_FILE)

    # Entonces
    assert not any(".infrastructure.models" in mod for mod in imports)
    assert "shared.database" not in imports


def test_bdd_seed_demo_data_creates_expected_entities_across_contexts(app, app_context):
    """
    Dado una base de datos vacía y una contraseña válida de demostración,
    Cuando se ejecuta seed_demo_data a través de los servicios de aplicación,
    Entonces se crean cuentas activas, perfiles verificados, 4 convocatorias (3 publicadas
    y 1 borrador), 2 postulaciones, 1 práctica con entregable y evaluación, sugerencias y notificaciones.
    """
    # Dado / Cuando
    created = seed_demo_data("Demo1234")

    # Entonces
    assert created is True

    user_repo = container.get_user_repository()
    intern_user = user_repo.find_by_email(DEMO_PRACTITIONER_EMAIL)
    company_user = user_repo.find_by_email(DEMO_COMPANY_EMAIL)
    assert intern_user is not None and intern_user.status == "activo"
    assert company_user is not None and company_user.status == "activo"

    intern_profile = container.get_intern_service().get_intern_profile(intern_user.id)
    company_profile = container.get_company_service().get_company_profile(company_user.id)
    assert intern_profile is not None and intern_profile.identity_verified is True
    assert company_profile is not None and company_profile.verified is True

    postings = container.get_job_posting_service().list_for_company(company_user.id)
    assert len(postings) == 4
    assert sum(1 for p in postings if p.status == "publicada") == 3
    assert sum(1 for p in postings if p.status == "borrador") == 1

    applications = container.get_job_application_service().list_for_intern(intern_user.id)
    assert len(applications) == 2
    assert sum(1 for a in applications if a.job_application.status == "seleccionada") == 1
    assert sum(1 for a in applications if a.job_application.status == "pendiente") == 1

    internships = container.get_internship_service().list_for_user(intern_user.id)
    assert len(internships) == 1
    assert len(internships[0].deliverables) == 1
    assert internships[0].deliverables[0].file_name == DEMO_DELIVERABLE_NAME
    assert len(internships[0].evaluations) == 1
    assert internships[0].evaluations[0].score == pytest.approx(85.0)

    suggestions = container.get_matching_service().suggest_job_postings(intern_user.id)
    assert len(suggestions) >= 2

    notif_service = container.get_notification_service()
    assert len(notif_service.list_notifications(intern_user.id)) >= 2
    assert len(notif_service.list_notifications(company_user.id)) >= 1

    pdf_path = Path(app.config["UPLOAD_FOLDER"]) / DEMO_DELIVERABLE_NAME
    assert pdf_path.is_file()


def test_bdd_seed_demo_data_is_idempotent(app_context):
    """
    Dado que los datos de demostración ya fueron sembrados previamente,
    Cuando se vuelve a invocar seed_demo_data,
    Entonces retorna False y no duplica convocatorias ni postulaciones.
    """
    # Dado
    assert seed_demo_data("Demo1234") is True
    company_user = container.get_user_repository().find_by_email(DEMO_COMPANY_EMAIL)
    postings_before = len(
        container.get_job_posting_service().list_for_company(company_user.id)
    )

    # Cuando
    created_again = seed_demo_data("Demo1234")

    # Entonces
    assert created_again is False
    postings_after = len(
        container.get_job_posting_service().list_for_company(company_user.id)
    )
    assert postings_after == postings_before


def test_bdd_seed_demo_data_enforces_domain_password_rules(app_context):
    """
    Dado una contraseña que incumple las reglas de dominio de identidad,
    Cuando se ejecuta seed_demo_data,
    Entonces el servicio de aplicación rechaza la operación lanzando DomainError.
    """
    # Dado / Cuando / Entonces
    with pytest.raises(DomainError):
        seed_demo_data("123")
