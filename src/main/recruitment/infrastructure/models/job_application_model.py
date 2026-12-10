from shared.database import db
from shared.mixins import TimestampMixin


class JobApplicationModel(TimestampMixin, db.Model):
    __tablename__ = "postulaciones"
    __table_args__ = (
        db.UniqueConstraint(
            "convocatoria_id",
            "practicante_id",
            name="uq_postulacion_convocatoria_practicante",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_posting_id = db.Column("convocatoria_id", db.Integer, db.ForeignKey("convocatorias.id"), nullable=False)
    intern_id = db.Column("practicante_id", db.Integer, nullable=False, index=True)
    status = db.Column("estado", db.String(40), nullable=False, default="pendiente")
    internship_started = db.Column(
        "practica_iniciada",
        db.Boolean,
        nullable=False,
        default=False,
        server_default=db.false(),
    )
