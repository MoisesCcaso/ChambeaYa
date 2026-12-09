"""remove cross-context foreign keys (A5 / #267)

Revision ID: a5b7c9d1e3f5
Revises: 9f12c0a8d4e1
Create Date: 2026-12-09
"""

from alembic import op


revision = "a5b7c9d1e3f5"
down_revision = "9f12c0a8d4e1"
branch_labels = None
depends_on = None

# Assigns deterministic names to unnamed constraints reflected from SQLite.
NAMING_CONVENTION = {
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
}

CROSS_CONTEXT_FKS = (
    # (table, fk_name, column, referred_table, index_name, unique_index)
    (
        "certificados",
        "fk_certificados_practica_id_practicas",
        "practica_id",
        "practicas",
        "ix_certificados_practica_id",
        True,
    ),
    (
        "sugerencias",
        "fk_sugerencias_practicante_id_practicantes",
        "practicante_id",
        "practicantes",
        "ix_sugerencias_practicante_id",
        False,
    ),
    (
        "sugerencias",
        "fk_sugerencias_convocatoria_id_convocatorias",
        "convocatoria_id",
        "convocatorias",
        "ix_sugerencias_convocatoria_id",
        False,
    ),
    (
        "notificaciones",
        "fk_notificaciones_usuario_destino_id_usuarios",
        "usuario_destino_id",
        "usuarios",
        None,  # ix_notificaciones_usuario_destino_id already exists
        False,
    ),
    (
        "practicas",
        "fk_practicas_postulacion_id",
        "postulacion_id",
        "postulaciones",
        "ix_practicas_postulacion_id",
        True,
    ),
    (
        "practicas",
        "fk_practicas_practicante_id_practicantes",
        "practicante_id",
        "practicantes",
        "ix_practicas_practicante_id",
        False,
    ),
    (
        "postulaciones",
        "fk_postulaciones_practicante_id_practicantes",
        "practicante_id",
        "practicantes",
        "ix_postulaciones_practicante_id",
        False,
    ),
    (
        "convocatorias",
        "fk_convocatorias_empresa_id_empresas",
        "empresa_id",
        "empresas",
        "ix_convocatorias_empresa_id",
        False,
    ),
    (
        "practicantes",
        "fk_practicantes_usuario_id_usuarios",
        "usuario_id",
        "usuarios",
        "ix_practicantes_usuario_id",
        True,
    ),
    (
        "empresas",
        "fk_empresas_usuario_id_usuarios",
        "usuario_id",
        "usuarios",
        "ix_empresas_usuario_id",
        True,
    ),
)


def upgrade():
    for table, fk_name, column, _referred, index_name, unique_index in CROSS_CONTEXT_FKS:
        with op.batch_alter_table(
            table, schema=None, naming_convention=NAMING_CONVENTION
        ) as batch_op:
            batch_op.drop_constraint(fk_name, type_="foreignkey")
            if index_name is not None:
                batch_op.create_index(batch_op.f(index_name), [column], unique=unique_index)


def downgrade():
    for table, fk_name, column, referred, index_name, _unique_index in reversed(CROSS_CONTEXT_FKS):
        with op.batch_alter_table(
            table, schema=None, naming_convention=NAMING_CONVENTION
        ) as batch_op:
            if index_name is not None:
                batch_op.drop_index(batch_op.f(index_name))
            batch_op.create_foreign_key(fk_name, referred, [column], ["id"])
