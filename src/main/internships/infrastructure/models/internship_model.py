from shared.database import db


class InternshipModel(db.Model):
    __tablename__ = "practicas"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    job_application_id = db.Column(
        "postulacion_id",
        db.Integer,
        unique=True,
        nullable=False,
        index=True,
    )
    intern_id = db.Column("practicante_id", db.Integer, nullable=False, index=True)
    # Copy of the company that owns the job posting (no foreign key: it belongs to another context).
    company_id = db.Column("empresa_id", db.Integer, nullable=False, index=True)
    status = db.Column("estado", db.String(20), nullable=False, default="EN_CURSO")

    deliverables = db.relationship(
        "DeliverableModel", backref="practica", cascade="all, delete-orphan", lazy="select"
    )
    evaluations = db.relationship(
        "EvaluationModel", backref="practica", cascade="all, delete-orphan", lazy="select"
    )
