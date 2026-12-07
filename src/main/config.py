import os
import secrets

from dotenv import load_dotenv


load_dotenv()


def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    # Without SECRET_KEY outside production: a random key per process.
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", "60"))
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///chambeaya.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # URL of the client app (views): used in email links and in the certificate QR.
    APP_URL = os.getenv("APP_URL", "http://127.0.0.1:5001")
    # Client origins allowed by CORS (comma separated, exact match).
    CLIENT_ORIGINS = os.getenv("CLIENT_ORIGINS", "http://127.0.0.1:5001")
    MAIL_DELIVERY_MODE = os.getenv("MAIL_DELIVERY_MODE", "console").lower()
    MAIL_SERVER = os.getenv("MAIL_SERVER")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_USE_TLS = env_bool("MAIL_USE_TLS", True)
    MAIL_USE_SSL = env_bool("MAIL_USE_SSL", False)
    MAIL_SENDER = os.getenv(
        "MAIL_SENDER",
        "ChambeaYa <no-reply@chambeaya.local>",
    )
    MAIL_TIMEOUT = int(os.getenv("MAIL_TIMEOUT", "15"))
    EXPOSE_AUTH_TOKENS = env_bool("EXPOSE_AUTH_TOKENS", False)
    DEMO_MODE = False
    DEMO_PASSWORD = os.getenv("DEMO_PASSWORD")


class DevelopmentConfig(Config):
    DEBUG = True
    EXPOSE_AUTH_TOKENS = env_bool(
        "EXPOSE_AUTH_TOKENS",
        Config.MAIL_DELIVERY_MODE != "smtp",
    )


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    EXPOSE_AUTH_TOKENS = True
    MAIL_DELIVERY_MODE = "console"


class DemoConfig(Config):
    DEBUG = False
    DEMO_MODE = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///chambeaya-demo.db",
    )
    EXPOSE_AUTH_TOKENS = True
    MAIL_DELIVERY_MODE = "console"


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    SESSION_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "demo": DemoConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
