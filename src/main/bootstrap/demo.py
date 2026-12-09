from pathlib import Path

import click
from flask import current_app
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from bootstrap.dependencies import container
from identity.application.user_application_service import UserApplicationService
from identity.domain.authentication_domain_service import AuthenticationDomainService
from identity.domain.i_auth_email_sender import IAuthEmailSender
from identity.infrastructure.werkzeug_password_hasher import WerkzeugPasswordHasher
from profiles.application.dtos import UpdateCompanyDTO, UpdateInternDTO
from recruitment.application.dtos import JobPostingCommand


DEMO_PRACTITIONER_EMAIL = "practicante@demo.local"
DEMO_COMPANY_EMAIL = "empresa@demo.local"
DEMO_DELIVERABLE_NAME = "informe-avance-demo.pdf"

DEMO_JOB_POSTINGS = (
    (
        "backend",
        JobPostingCommand(
            title="Practicante de desarrollo backend",
            description=(
                "Apoyo en el desarrollo de servicios web, pruebas y documentación "
                "de una plataforma empresarial."
            ),
            required_skills=["Python", "Flask", "SQL"],
            benefits=["Mentoría técnica", "Horario flexible", "Constancia"],
        ),
        True,
    ),
    (
        "data",
        JobPostingCommand(
            title="Practicante de análisis de datos",
            description=(
                "Preparación de datos, consultas SQL y elaboración de reportes "
                "para apoyar decisiones operativas."
            ),
            required_skills=["SQL", "Python", "Análisis de datos"],
            benefits=["Capacitación", "Modalidad híbrida"],
        ),
        True,
    ),
    (
        "qa",
        JobPostingCommand(
            title="Practicante de aseguramiento de calidad",
            description=(
                "Ejecución de pruebas funcionales y documentación de incidencias "
                "en aplicaciones web."
            ),
            required_skills=["Git", "SQL"],
            benefits=["Mentoría", "Horario flexible"],
        ),
        True,
    ),
    (
        "draft",
        JobPostingCommand(
            title="Practicante de soporte de productos digitales",
            description="Borrador preparado para demostrar la edición y publicación.",
            required_skills=["Comunicación", "Git"],
            benefits=["Capacitación"],
        ),
        False,
    ),
)


class _SilentAuthEmailSender(IAuthEmailSender):
    """Avoids sending real emails while registering demo accounts through UserApplicationService."""

    def send_activation(self, recipient, token):
        return None

    def send_password_reset(self, recipient, token):
        return None

    def send_test(self, recipient):
        return None


def _create_demo_pdf():
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)
    target = upload_folder / DEMO_DELIVERABLE_NAME
    if target.is_file():
        return

    pdf = canvas.Canvas(str(target), pagesize=A4)
    _, height = A4
    pdf.setTitle("Informe de avance de práctica")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(72, height - 90, "Informe de avance de práctica")
    pdf.setFont("Helvetica", 11)
    text = pdf.beginText(72, height - 130)
    for line in (
        "Practicante: Andrea Quispe",
        "Actividad: Desarrollo de un módulo de reportes con Python y Flask.",
        "Estado: Entregable revisado para fines de demostración.",
    ):
        text.textLine(line)
    pdf.drawText(text)
    pdf.save()


def _demo_accounts_exist():
    user_repo = container.get_user_repository()
    return (
        user_repo.find_by_email(DEMO_PRACTITIONER_EMAIL) is not None
        or user_repo.find_by_email(DEMO_COMPANY_EMAIL) is not None
    )


def _build_demo_user_service():
    return UserApplicationService(
        container.get_user_repository(),
        AuthenticationDomainService(WerkzeugPasswordHasher()),
        email_sender=_SilentAuthEmailSender(),
    )


def _seed_identity(password):
    user_service = _build_demo_user_service()
    practitioner_user = user_service.register_user(
        DEMO_PRACTITIONER_EMAIL, password, password, "practicante"
    )
    user_service.activate_account(practitioner_user.activation_token)

    company_user = user_service.register_user(
        DEMO_COMPANY_EMAIL, password, password, "empresa"
    )
    user_service.activate_account(company_user.activation_token)
    return practitioner_user, company_user


def _seed_profiles(practitioner_user_id, company_user_id):
    intern_service = container.get_intern_service()
    intern_service.update_intern(
        practitioner_user_id,
        UpdateInternDTO(
            first_names="Andrea",
            last_names="Quispe",
            dni="72483915",
            university_id_card="202612345",
            skills=["Python", "Flask", "SQL", "Git", "Análisis de datos"],
            education=["Ingeniería de Sistemas · Universidad Nacional de San Agustín"],
        ),
    )
    intern_service.verify_profile(practitioner_user_id)

    company_service = container.get_company_service()
    company_service.update_company(
        company_user_id,
        UpdateCompanyDTO(
            legal_name="Innovación Andina S.A.C.",
            ruc="20100070970",
        ),
    )


def _seed_recruitment(company_user_id, practitioner_user_id):
    posting_service = container.get_job_posting_service()
    postings = {}
    for key, command, should_publish in DEMO_JOB_POSTINGS:
        posting = posting_service.create_job_posting(company_user_id, command)
        if should_publish:
            posting = posting_service.publish(company_user_id, posting.id)
        postings[key] = posting

    application_service = container.get_job_application_service()
    selected_application = application_service.apply(
        practitioner_user_id, postings["backend"].id
    )
    application_service.apply(practitioner_user_id, postings["qa"].id)
    selected_application = application_service.select_candidate(
        company_user_id, selected_application.id
    )
    return selected_application, postings["qa"]


def _seed_internships(company_user_id, practitioner_user_id, selected_application_id):
    internship_service = container.get_internship_service()
    internship = internship_service.start_internship(
        company_user_id, selected_application_id
    )
    internship_service.upload_deliverable(
        practitioner_user_id, internship.id, DEMO_DELIVERABLE_NAME
    )
    internship_service.evaluate(company_user_id, internship.id, 85.0)
    return internship


def _seed_matching(practitioner_user_id):
    matching_service = container.get_matching_service()
    matching_service.calculate_for_intern(practitioner_user_id)


def _seed_notifications(company_user_id, qa_opening_id):
    notification_service = container.get_notification_service()
    notification_service.create_notification(
        recipient_user_id=company_user_id,
        notification_type="NUEVA_POSTULACION",
        message="Tienes una postulación pendiente por revisar",
        metadata={"convocatoria_id": qa_opening_id},
    )


def seed_demo_data(password):
    if _demo_accounts_exist():
        _create_demo_pdf()
        return False

    practitioner_user, company_user = _seed_identity(password)
    _seed_profiles(practitioner_user.id, company_user.id)
    selected_application, qa_opening = _seed_recruitment(
        company_user.id, practitioner_user.id
    )
    _seed_internships(company_user.id, practitioner_user.id, selected_application.id)
    _seed_matching(practitioner_user.id)
    _seed_notifications(company_user.id, qa_opening.id)
    _create_demo_pdf()
    return True


def register_demo_commands(app):
    @app.cli.command("seed-demo")
    def seed_demo_command():
        """Loads demo accounts and data for a local presentation."""
        password = current_app.config.get("DEMO_PASSWORD")
        if not password:
            raise click.ClickException(
                "Define DEMO_PASSWORD en tu .env (ver .env.example)."
            )
        created = seed_demo_data(password)
        if created:
            click.secho("Datos de demostración creados correctamente.", fg="green")
        else:
            click.secho(
                "La demostración ya estaba preparada; no se duplicaron datos.",
                fg="yellow",
            )
        click.echo(f"Practicante: {DEMO_PRACTITIONER_EMAIL} / {password}")
        click.echo(f"Empresa:      {DEMO_COMPANY_EMAIL} / {password}")
