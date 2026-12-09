"""BDD tests for issue #267 (A5): no cross-context foreign keys and Alembic migration."""

from datetime import datetime, timezone
from pathlib import Path

import pytest
from flask_migrate import downgrade, upgrade
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError

from bootstrap.app import create_app
from identity.infrastructure.models.user_model import UserModel
from internships.infrastructure.models.deliverable_model import DeliverableModel
from profiles.infrastructure.models.intern_model import InternModel
from shared.database import db

MIGRATIONS_DIR = str(
    Path(__file__).resolve().parents[2] / "main" / "bootstrap" / "migrations"
)

TABLE_OWNER_CONTEXT = {
    "usuarios": "identity",
    "practicantes": "profiles",
    "empresas": "profiles",
    "notificaciones": "notifications",
    "convocatorias": "recruitment",
    "postulaciones": "recruitment",
    "practicas": "internships",
    "entregables": "internships",
    "evaluaciones": "internships",
    "certificados": "certification",
    "sugerencias": "matching",
}

EXPECTED_INTRA_CONTEXT_FKS = {
    ("entregables", "practica_id", "practicas"),
    ("evaluaciones", "practica_id", "practicas"),
    ("postulaciones", "convocatoria_id", "convocatorias"),
}

CROSS_CONTEXT_ID_COLUMNS = (
    ("practicantes", "usuario_id"),
    ("empresas", "usuario_id"),
    ("notificaciones", "usuario_destino_id"),
    ("convocatorias", "empresa_id"),
    ("postulaciones", "practicante_id"),
    ("practicas", "postulacion_id"),
    ("practicas", "practicante_id"),
    ("certificados", "practica_id"),
    ("sugerencias", "practicante_id"),
    ("sugerencias", "convocatoria_id"),
)


def _collect_db_fks(engine):
    inspector = sa_inspect(engine)
    found = set()
    for table_name in TABLE_OWNER_CONTEXT:
        for fk in inspector.get_foreign_keys(table_name):
            for col in fk["constrained_columns"]:
                found.add((table_name, col, fk["referred_table"]))
    return found


def _table_has_index_on(engine, table_name, column_name):
    inspector = sa_inspect(engine)
    return any(
        column_name in idx["column_names"]
        for idx in inspector.get_indexes(table_name)
    )


def test_bdd_metadata_has_only_intra_context_fks_and_indexes_cross_context_ids(app_context):
    """
    Dado el esquema ORM completo del monolito modular,
    Cuando se inspeccionan las Foreign Keys e índices de todas las tablas,
    Entonces solo existen las 3 FKs internas de cada contexto y las 10 columnas de ID
    entre contextos cuentan con índice sin FK cruzada.
    """
    # Dado / Cuando
    actual_fks = _collect_db_fks(db.engine)
    cross_context_fks = {
        fk
        for fk in actual_fks
        if TABLE_OWNER_CONTEXT[fk[0]] != TABLE_OWNER_CONTEXT[fk[2]]
    }

    # Entonces
    assert cross_context_fks == set()
    assert actual_fks == EXPECTED_INTRA_CONTEXT_FKS
    for table_name, column_name in CROSS_CONTEXT_ID_COLUMNS:
        assert _table_has_index_on(db.engine, table_name, column_name), (
            f"Falta índice en {table_name}.{column_name}"
        )


def test_bdd_deleting_user_succeeds_without_cross_context_fk_and_keeps_intern(app_context):
    """
    Dado un UserModel (identity) y un InternModel (profiles) persistidos en BD,
    Cuando se elimina el UserModel y se confirma la transacción en SQLite,
    Entonces la eliminación tiene éxito sin IntegrityError y el InternModel persiste intacto.
    """
    # Dado
    user = UserModel(
        email="desacoplado@test.local",
        password_hash="hash-prueba",
        role="practicante",
        status="activo",
    )
    db.session.add(user)
    db.session.flush()

    intern = InternModel(
        user_id=user.id,
        first_names="Carlos",
        last_names="Vega",
    )
    db.session.add(intern)
    db.session.commit()
    intern_id = intern.id

    # Cuando
    db.session.delete(user)
    db.session.commit()

    # Entonces
    assert db.session.get(InternModel, intern_id) is not None


def test_bdd_intra_context_fk_remains_enforced_in_sqlite(app_context):
    """
    Dado que PRAGMA foreign_keys=ON sigue activo para integridad intra-contexto,
    Cuando se intenta insertar un DeliverableModel apuntando a una práctica inexistente,
    Entonces SQLite rechaza la operación con IntegrityError.
    """
    # Dado
    orphan_deliverable = DeliverableModel(
        internship_id=999999,
        file_name="informe.pdf",
        uploaded_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )

    # Cuando / Entonces
    db.session.add(orphan_deliverable)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_bdd_alembic_upgrade_and_downgrade_preserve_data_across_all_tables(tmp_path):
    """
    Dado una base de datos SQLite en la revisión 9f12c0a8d4e1 con filas en las 11 tablas,
    Cuando se ejecuta upgrade a a5b7c9d1e3f5, downgrade a 9f12c0a8d4e1 y upgrade nuevamente,
    Entonces se eliminan y restauran las 10 FKs entre contextos sin perder ningún registro.
    """
    db_file = tmp_path / "migration_a5.db"
    app = create_app("testing")
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_file}",
    )

    with app.app_context():
        # Dado: BD migrada hasta la revisión previa (con las 10 FKs cruzadas) y poblada con datos
        upgrade(directory=MIGRATIONS_DIR, revision="9f12c0a8d4e1")

        fks_before = _collect_db_fks(db.engine)
        assert len(fks_before) == 13

        now = "2026-12-09 10:00:00"
        with db.engine.begin() as conn:
            conn.exec_driver_sql(
                "INSERT INTO usuarios (id, email, password_hash, tipo, estado, created_at, updated_at) "
                "VALUES (1, 'int@test.local', 'h', 'practicante', 'activo', ?, ?), "
                "(2, 'emp@test.local', 'h', 'empresa', 'activo', ?, ?)",
                (now, now, now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO practicantes (id, usuario_id, nombres, apellidos, score_reputacion, "
                "identidad_verificada, created_at, updated_at) "
                "VALUES (1, 1, 'Ana', 'Paredes', 4.5, 1, ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO empresas (id, usuario_id, razon_social, ruc, verificada, created_at, updated_at) "
                "VALUES (1, 2, 'Tech SAC', '20123456789', 1, ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO convocatorias (id, empresa_id, titulo, estado, created_at, updated_at) "
                "VALUES (1, 1, 'Backend Dev', 'publicada', ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO postulaciones (id, convocatoria_id, practicante_id, estado, created_at, updated_at) "
                "VALUES (1, 1, 1, 'seleccionada', ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO practicas (id, postulacion_id, practicante_id, estado) "
                "VALUES (1, 1, 1, 'FINALIZADA')"
            )
            conn.exec_driver_sql(
                "INSERT INTO entregables (id, practica_id, archivo, fecha_subida) "
                "VALUES (1, 1, 'entregable1.pdf', ?)",
                (now,),
            )
            conn.exec_driver_sql(
                "INSERT INTO evaluaciones (id, practica_id, puntaje, fecha_evaluacion) "
                "VALUES (1, 1, 18.5, ?)",
                (now,),
            )
            conn.exec_driver_sql(
                "INSERT INTO certificados (id, practica_id, codigo_qr_valor, created_at, updated_at) "
                "VALUES (1, 1, 'CERT-001', ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO sugerencias (id, practicante_id, convocatoria_id, puntaje_match, created_at, updated_at) "
                "VALUES (1, 1, 1, 0.9, ?, ?)",
                (now, now),
            )
            conn.exec_driver_sql(
                "INSERT INTO notificaciones (id, usuario_destino_id, tipo, mensaje, leida, created_at, updated_at) "
                "VALUES (1, 1, 'sistema', 'Hola', 0, ?, ?)",
                (now, now),
            )

        # Cuando: upgrade a a5b7c9d1e3f5
        upgrade(directory=MIGRATIONS_DIR, revision="a5b7c9d1e3f5")

        # Entonces: solo quedan las 3 FKs intra-contexto, índices presentes y datos intactos
        assert _collect_db_fks(db.engine) == EXPECTED_INTRA_CONTEXT_FKS
        for table_name, column_name in CROSS_CONTEXT_ID_COLUMNS:
            assert _table_has_index_on(db.engine, table_name, column_name)

        with db.engine.connect() as conn:
            for table_name in TABLE_OWNER_CONTEXT:
                count = conn.exec_driver_sql(f"SELECT COUNT(*) FROM {table_name}").scalar()
                assert count >= 1, f"Se perdieron datos en {table_name} tras upgrade"

        # Cuando: downgrade de vuelta a 9f12c0a8d4e1
        downgrade(directory=MIGRATIONS_DIR, revision="9f12c0a8d4e1")

        # Entonces: las 13 FKs originales vuelven a existir y los datos siguen intactos
        assert len(_collect_db_fks(db.engine)) == 13
        with db.engine.connect() as conn:
            for table_name in TABLE_OWNER_CONTEXT:
                count = conn.exec_driver_sql(f"SELECT COUNT(*) FROM {table_name}").scalar()
                assert count >= 1, f"Se perdieron datos en {table_name} tras downgrade"

        # Y volver a hacer upgrade a head es idempotente
        upgrade(directory=MIGRATIONS_DIR, revision="head")
        assert _collect_db_fks(db.engine) == EXPECTED_INTRA_CONTEXT_FKS
