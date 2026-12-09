from shared.database import db
from shared.mixins import TimestampMixin


class CompanyModel(TimestampMixin, db.Model):
    __tablename__ = "empresas"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column("usuario_id", db.Integer, unique=True, nullable=False, index=True)
    legal_name = db.Column("razon_social", db.String(180), nullable=True)
    ruc = db.Column(db.String(20), unique=True, nullable=False)
    verified = db.Column("verificada", db.Boolean, nullable=False, default=False)
