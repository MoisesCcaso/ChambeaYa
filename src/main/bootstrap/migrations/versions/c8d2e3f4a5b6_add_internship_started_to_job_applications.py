"""add internship_started to job applications (A1 / #278)

Revision ID: c8d2e3f4a5b6
Revises: b7c1d2e3f4a5
Create Date: 2026-12-09
"""

from alembic import op
import sqlalchemy as sa


revision = "c8d2e3f4a5b6"
down_revision = "b7c1d2e3f4a5"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("postulaciones", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "practica_iniciada",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )

    # Applications that already have an internship are locked from now on.
    op.execute(
        """
        UPDATE postulaciones SET practica_iniciada = 1
        WHERE id IN (SELECT postulacion_id FROM practicas)
        """
    )


def downgrade():
    with op.batch_alter_table("postulaciones", schema=None) as batch_op:
        batch_op.drop_column("practica_iniciada")
