import os
from pathlib import Path

from flask import Flask

from config import config_by_name
from bootstrap.cors import register_cors
from bootstrap.demo import register_demo_commands
from bootstrap.email_cli import register_email_commands
from bootstrap.error_handlers import register_error_handlers
from bootstrap.routes import register_routes
from bootstrap import models  # noqa: F401
from shared.database import db, migrate

def create_app(config_name=None):
    project_root = Path(__file__).resolve().parents[3]
    instance_path = project_root / "instance"
    # The API authenticates with explicit Bearer JWT headers, not browser cookies or sessions.
    # CSRF middleware belongs to the separate browser client, which enables it in client.app.
    app = Flask(
        __name__,
        instance_path=str(instance_path),
        instance_relative_config=True,
        static_folder=None,  # the API only answers JSON; views and assets live in the client app
    )

    selected_config = config_name or os.getenv("FLASK_ENV", "default")
    app.config.from_object(config_by_name.get(selected_config, config_by_name["default"]))
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY debe configurarse en producción")
    app.config.setdefault(
        "UPLOAD_FOLDER",
        os.path.join(app.instance_path, "uploads", "entregables"),
    )
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    migrations_directory = Path(__file__).resolve().parent / "migrations"
    migrate.init_app(app, db, directory=str(migrations_directory))

    register_cors(app)
    register_routes(app)
    register_demo_commands(app)
    register_email_commands(app)
    register_error_handlers(app)
    return app
