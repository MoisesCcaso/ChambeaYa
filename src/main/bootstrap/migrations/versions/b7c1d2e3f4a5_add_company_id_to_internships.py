"""add company_id to internships (A7 / #279)

Revision ID: b7c1d2e3f4a5
Revises: a5b7c9d1e3f5
Create Date: 2026-12-09
"""

from alembic import op
import sqlalchemy as sa


revision = "b7c1d2e3f4a5"
down_revision = "a5b7c9d1e3f5"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("practicas", schema=None) as batch_op:
        batch_op.add_column(sa.Column("empresa_id", sa.Integer(), nullable=True))

    # Existing internships take the company of the job posting they came from.
    op.execute(
        """
        UPDATE practicas SET empresa_id = (
            SELECT c.empresa_id
            FROM postulaciones p
            JOIN convocatorias c ON c.id = p.convocatoria_id
            WHERE p.id = practicas.postulacion_id
        )
        """
    )

    with op.batch_alter_table("practicas", schema=None) as batch_op:
        batch_op.alter_column("empresa_id", existing_type=sa.Integer(), nullable=False)
        batch_op.create_index(batch_op.f("ix_practicas_empresa_id"), ["empresa_id"], unique=False)


def downgrade():
    with op.batch_alter_table("practicas", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_practicas_empresa_id"))
        batch_op.drop_column("empresa_id")
