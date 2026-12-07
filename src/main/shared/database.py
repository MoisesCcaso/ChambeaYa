import json

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Text, event
from sqlalchemy.engine import Engine
from sqlalchemy.types import TypeDecorator


db = SQLAlchemy()
migrate = Migrate()


class JsonList(TypeDecorator):
    """Persist Python lists as JSON text and read malformed values as empty lists."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, _dialect):
        return json.dumps(value or [], ensure_ascii=False)

    def process_result_value(self, value, _dialect):
        if not value:
            return []

        try:
            parsed = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return []

        return parsed if isinstance(parsed, list) else []


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    if dbapi_connection.__class__.__module__.startswith("sqlite3"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
