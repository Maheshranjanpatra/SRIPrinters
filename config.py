import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
STORAGE_DIR = BASE_DIR / "storage"

load_dotenv(BASE_DIR / ".env", override=False)


def env_bool(name, default=False):
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_int(name, default):
    value = os.getenv(name)

    if value is None or not value.strip():
        return default

    try:
        parsed = int(value.strip())
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a valid integer.") from exc

    return parsed


def env_float(name, default):
    value = os.getenv(name)

    if value is None or not value.strip():
        return default

    try:
        parsed = float(value.strip())
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a valid number.") from exc

    if parsed != parsed or parsed in (float("inf"), float("-inf")):
        raise RuntimeError(f"{name} must be a finite number.")

    return parsed


def env_list(name, default):
    value = os.getenv(name)

    if value is None or not value.strip():
        return tuple(default)

    return tuple(item.strip() for item in value.split(",") if item.strip())


def env_path(name, default):
    value = os.getenv(name)

    path = (
        Path(value.strip()).expanduser() if value and value.strip() else Path(default)
    )

    if not path.is_absolute():
        path = BASE_DIR / path

    return path.resolve()


def get_database_url():
    database_url = os.getenv("DATABASE_URL", "").strip()

    if not database_url:
        database_path = INSTANCE_DIR / "sri_printers.db"
        return f"sqlite:///{database_path.as_posix()}"

    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql+psycopg://", 1)

    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)

    if database_url.startswith("sqlite:///"):
        database_path = database_url[len("sqlite:///") :]

        if database_path != ":memory:" and not database_url.startswith("sqlite:////"):
            path = Path(database_path).expanduser()
            if not path.is_absolute():
                if path.parts and path.parts[0] == "instance":
                    path = BASE_DIR / path
                else:
                    path = INSTANCE_DIR / path
            return f"sqlite:///{path.resolve().as_posix()}"

    return database_url


class Config:
    # Application
    BASE_DIR = BASE_DIR
    INSTANCE_DIR = INSTANCE_DIR
    STORAGE_DIR = STORAGE_DIR

    SECRET_KEY = os.getenv("SECRET_KEY")
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
    ADMIN_DISPLAY_NAME = (
        os.getenv("ADMIN_DISPLAY_NAME", "Administrator").strip() or "Administrator"
    )
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "").strip()
    ADMIN_LOGIN_MAX_ATTEMPTS = env_int("ADMIN_LOGIN_MAX_ATTEMPTS", 5)
    ADMIN_LOGIN_WINDOW_SECONDS = env_int("ADMIN_LOGIN_WINDOW_SECONDS", 900)
    ADMIN_LOGIN_BLOCK_SECONDS = env_int("ADMIN_LOGIN_BLOCK_SECONDS", 900)
    ADMIN_LOGIN_ATTEMPT_RETENTION_SECONDS = env_int(
        "ADMIN_LOGIN_ATTEMPT_RETENTION_SECONDS", 604800
    )
    ADMIN_SESSION_IDLE_MINUTES = env_int("ADMIN_SESSION_IDLE_MINUTES", 60)
    DEBUG = env_bool("FLASK_DEBUG", False)
    TESTING = env_bool("TESTING", False)
    TRUST_PROXY = env_bool("TRUST_PROXY", False)
    HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    PORT = env_int("FLASK_PORT", 5000)

    # Database
    SQLALCHEMY_DATABASE_URI = get_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Upload restrictions
    MAX_CONTENT_LENGTH = 4_400_000

    # Public shop information is managed through the admin database.
    SHOP_NAME = "SRI Printers"
    SHOP_TAGLINE = ""

    SHOP_PHONE = ""
    SHOP_PHONE_RAW = ""

    SHOP_WHATSAPP_NUMBER = ""
    SHOP_WHATSAPP_DISPLAY = ""

    SHOP_EMAIL = ""

    SHOP_INSTAGRAM_HANDLE = ""
    SHOP_INSTAGRAM_URL = ""

    SHOP_ADDRESS = ""
    SHOP_MAP_URL = ""

    # Session and security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = env_bool(
        "SESSION_COOKIE_SECURE", not env_bool("FLASK_DEBUG", False)
    )
    SESSION_COOKIE_SAMESITE = "Lax"

    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_REFRESH_EACH_REQUEST = True


    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = env_int("WTF_CSRF_TIME_LIMIT", 3600)

    # Pagination
    ADMIN_ITEMS_PER_PAGE = env_int("ADMIN_ITEMS_PER_PAGE", 25)
    PUBLIC_ITEMS_PER_PAGE = env_int("PUBLIC_ITEMS_PER_PAGE", 20)

    # Flask
    JSON_SORT_KEYS = False

    # Backblaze B2 (S3-compatible)
    B2_KEY_ID = os.getenv("B2_KEY_ID", "").strip()
    B2_APPLICATION_KEY = os.getenv("B2_APPLICATION_KEY", "").strip()
    B2_BUCKET_NAME = os.getenv("B2_BUCKET_NAME", "").strip()
    B2_REGION = os.getenv("B2_REGION", "").strip()
    B2_ENDPOINT = os.getenv("B2_ENDPOINT", "").strip()
