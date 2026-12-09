"""BDD regression tests for issue #266 (A6): no cross-context ORM relationships."""

from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError

from identity.infrastructure.models.user_model import UserModel
from internships.infrastructure.models.internship_model import InternshipModel
from profiles.infrastructure.models.company_model import CompanyModel
from profiles.infrastructure.models.intern_model import InternModel
from recruitment.infrastructure.models.job_posting_model import JobPostingModel
from shared.database import db


def test_bdd_orm_models_declare_no_cross_context_relationships():
    """
    Dado los modelos ORM de los contextos identity, profiles y recruitment,
    Cuando se inspeccionan sus relaciones SQLAlchemy declaradas,
    Entonces ninguno declara relationship() hacia modelos de otro contexto,
    mientras que InternshipModel conserva sus relaciones internas.
    """
    # Dado / Cuando
    user_rels = set(sa_inspect(UserModel).relationships.keys())
    intern_rels = set(sa_inspect(InternModel).relationships.keys())
    company_rels = set(sa_inspect(CompanyModel).relationships.keys())
    posting_rels = set(sa_inspect(JobPostingModel).relationships.keys())
    internship_rels = set(sa_inspect(InternshipModel).relationships.keys())

    # Entonces
    assert user_rels == set()
    assert intern_rels == set()
    assert company_rels == set()
    assert posting_rels == set()
    assert internship_rels == {"deliverables", "evaluations"}


def test_bdd_deleting_user_does_not_cascade_delete_intern_profile(app_context):
    """
    Dado un UserModel (identity) y un InternModel (profiles) persistidos en BD,
    Cuando se elimina el UserModel desde la sesión ORM,
    Entonces no se dispara cascada ORM sobre InternModel y el perfil permanece en BD.
    """
    # Dado
    user = UserModel(
        email="sin-cascada-practicante@test.local",
        password_hash="hash-prueba",
        role="practicante",
        status="activo",
    )
    db.session.add(user)
    db.session.flush()

    intern = InternModel(
        user_id=user.id,
        first_names="Lucia",
        last_names="Mendoza",
    )
    db.session.add(intern)
    db.session.commit()
    intern_id = intern.id

    # Cuando
    db.session.delete(user)

    # Entonces: SQLAlchemy no marca InternModel para eliminación en cascada
    assert intern not in db.session.deleted

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

    assert db.session.get(InternModel, intern_id) is not None


def test_bdd_deleting_user_does_not_cascade_delete_company_profile(app_context):
    """
    Dado un UserModel (identity) y un CompanyModel (profiles) persistidos en BD,
    Cuando se elimina el UserModel desde la sesión ORM,
    Entonces no se dispara cascada ORM sobre CompanyModel y la empresa permanece en BD.
    """
    # Dado
    user = UserModel(
        email="sin-cascada-empresa@test.local",
        password_hash="hash-prueba",
        role="empresa",
        status="activo",
    )
    db.session.add(user)
    db.session.flush()

    company = CompanyModel(
        user_id=user.id,
        legal_name="Empresa Sin Cascada S.A.C.",
        ruc="20123456789",
        verified=True,
    )
    db.session.add(company)
    db.session.commit()
    company_id = company.id

    # Cuando
    db.session.delete(user)

    # Entonces: SQLAlchemy no marca CompanyModel para eliminación en cascada
    assert company not in db.session.deleted

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

    assert db.session.get(CompanyModel, company_id) is not None


def test_bdd_deleting_company_does_not_cascade_delete_job_postings(app_context):
    """
    Dado un CompanyModel (profiles) y una JobPostingModel (recruitment) persistidos en BD,
    Cuando se elimina el CompanyModel desde la sesión ORM,
    Entonces no se dispara cascada ORM sobre JobPostingModel y la convocatoria permanece en BD.
    """
    # Dado
    user = UserModel(
        email="sin-cascada-convocatoria@test.local",
        password_hash="hash-prueba",
        role="empresa",
        status="activo",
    )
    db.session.add(user)
    db.session.flush()

    company = CompanyModel(
        user_id=user.id,
        legal_name="Empresa Reclutadora S.A.C.",
        ruc="20987654321",
        verified=True,
    )
    db.session.add(company)
    db.session.flush()

    posting = JobPostingModel(
        company_id=company.id,
        title="Practicante Backend Python",
        status="publicada",
    )
    db.session.add(posting)
    db.session.commit()
    posting_id = posting.id

    # Cuando
    db.session.delete(company)

    # Entonces: SQLAlchemy no marca JobPostingModel para eliminación en cascada
    assert posting not in db.session.deleted

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

    assert db.session.get(JobPostingModel, posting_id) is not None
