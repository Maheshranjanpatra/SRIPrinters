import os
from pathlib import Path
from datetime import timedelta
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

    return tuple(
        item.strip()
        for item in value.split(",")
        if item.strip()
    )


def env_path(name, default):
    value = os.getenv(name)

    path = Path(value.strip()).expanduser() if value and value.strip() else Path(default)

    if not path.is_absolute():
        path = BASE_DIR / path

    return path.resolve()


def get_database_url():
    database_url = os.getenv("DATABASE_URL", "").strip()

    if not database_url:
        database_path = INSTANCE_DIR / "sri_printers.db"
        return f"sqlite:///{database_path.as_posix()}"

    if database_url.startswith("postgres://"):
        return database_url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1
        )

    if database_url.startswith("postgresql://"):
        return database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )

    if database_url.startswith("sqlite:///"):
        database_path = database_url[len("sqlite:///"):]

        if database_path != ":memory:" and not database_url.startswith("sqlite:////"):
            path = Path(database_path).expanduser()

            if not path.is_absolute():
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
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "").strip()
    ADMIN_LOGIN_MAX_ATTEMPTS = env_int("ADMIN_LOGIN_MAX_ATTEMPTS", 5)
    ADMIN_LOGIN_WINDOW_SECONDS = env_int("ADMIN_LOGIN_WINDOW_SECONDS", 900)
    ADMIN_LOGIN_BLOCK_SECONDS = env_int("ADMIN_LOGIN_BLOCK_SECONDS", 900)
    ADMIN_SESSION_IDLE_MINUTES = env_int("ADMIN_SESSION_IDLE_MINUTES", 60)
    DEBUG = env_bool("FLASK_DEBUG", False)
    HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    PORT = env_int("FLASK_PORT", 5000)

    # Database
    SQLALCHEMY_DATABASE_URI = get_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True
    }

    # Storage directories
    PRINT_FILES_FOLDER = env_path(
        "PRINT_FILES_FOLDER",
        STORAGE_DIR / "print_files"
    )
    PRODUCT_IMAGES_FOLDER = env_path(
        "PRODUCT_IMAGES_FOLDER",
        STORAGE_DIR / "product_images"
    )
    TEMPORARY_FOLDER = env_path(
        "TEMPORARY_FOLDER",
        STORAGE_DIR / "temporary"
    )

    # Upload restrictions
    MAX_CONTENT_LENGTH_MB = env_int("MAX_CONTENT_LENGTH_MB", 25)
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH_MB * 1024 * 1024

    MAX_PRINT_FILE_SIZE_MB = env_int("MAX_PRINT_FILE_SIZE_MB", 25)
    MAX_PRINT_COPIES = env_int("MAX_PRINT_COPIES", 99)

    ALLOWED_PRINT_EXTENSIONS = tuple(
        extension.lower()
        for extension in env_list(
            "ALLOWED_PRINT_EXTENSIONS",
            ("pdf", "doc", "docx", "ppt", "pptx", "jpg", "jpeg", "png")
        )
    )

    ALLOWED_IMAGE_EXTENSIONS = tuple(
        extension.lower()
        for extension in env_list(
            "ALLOWED_IMAGE_EXTENSIONS",
            ("jpg", "jpeg", "png", "webp")
        )
    )

    # Printing settings
    PRICE_BW_PER_PAGE = env_float("PRICE_BW_PER_PAGE", 3.0)
    PRICE_COLOR_PER_PAGE = env_float("PRICE_COLOR_PER_PAGE", 10.0)

    DEFAULT_PAPER_SIZE = os.getenv("DEFAULT_PAPER_SIZE", "A4").strip()
    DEFAULT_PRINT_SIDES = os.getenv("DEFAULT_PRINT_SIDES", "single").strip().lower()

    PAPER_SIZES = env_list(
        "PAPER_SIZES",
        ("A4", "A3", "A5", "Legal", "Letter")
    )

    PRINT_SIDES = tuple(
        side.lower()
        for side in env_list(
            "PRINT_SIDES",
            ("single", "double")
        )
    )

    # Shop information
    SHOP_NAME = os.getenv("SHOP_NAME", "SRI Printers")
    SHOP_TAGLINE = os.getenv("SHOP_TAGLINE", "")

    SHOP_PHONE = os.getenv("SHOP_PHONE", "")
    SHOP_PHONE_RAW = os.getenv("SHOP_PHONE_RAW", "")

    SHOP_WHATSAPP_NUMBER = os.getenv("SHOP_WHATSAPP_NUMBER", "")
    SHOP_WHATSAPP_DISPLAY = os.getenv("SHOP_WHATSAPP_DISPLAY", "")

    SHOP_EMAIL = os.getenv("SHOP_EMAIL", "")

    SHOP_INSTAGRAM_HANDLE = os.getenv("SHOP_INSTAGRAM_HANDLE", "")
    SHOP_INSTAGRAM_URL = os.getenv("SHOP_INSTAGRAM_URL", "")

    SHOP_ADDRESS = os.getenv("SHOP_ADDRESS", "")
    SHOP_MAP_URL = os.getenv("SHOP_MAP_URL", "")

    # Delivery settings
    SHOP_LATITUDE = env_float("SHOP_LATITUDE", 19.9060168)
    SHOP_LONGITUDE = env_float("SHOP_LONGITUDE", 83.1523823)

    DELIVERY_BASE_PRICE = env_float("DELIVERY_BASE_PRICE", 20.0)
    DELIVERY_PRICE_PER_KM = env_float("DELIVERY_PRICE_PER_KM", 5.0)
    DELIVERY_MAX_DISTANCE_KM = env_float("DELIVERY_MAX_DISTANCE_KM", 30.0)
    DELIVERY_ROUTING_TIMEOUT = env_int("DELIVERY_ROUTING_TIMEOUT", 15)
    DELIVERY_ROUTING_PROVIDER = os.getenv(
        "DELIVERY_ROUTING_PROVIDER",
        "local"
    ).strip().lower()
    DELIVERY_LOCAL_ROAD_FACTOR = env_float(
        "DELIVERY_LOCAL_ROAD_FACTOR",
        1.25
    )
    DELIVERY_LOCAL_AVERAGE_SPEED_KMH = env_float(
        "DELIVERY_LOCAL_AVERAGE_SPEED_KMH",
        25.0
    )
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

    # Telegram notifications
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET")

    TELEGRAM_ORDER_NOTIFICATIONS = env_bool(
        "TELEGRAM_ORDER_NOTIFICATIONS",
        True
    )
    NOTIFICATION_TIMEOUT = env_int("NOTIFICATION_TIMEOUT", 10)

    # Google authentication
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

    # Email
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = env_int("MAIL_PORT", 587)
    MAIL_USE_TLS = env_bool("MAIL_USE_TLS", True)
    MAIL_USE_SSL = env_bool("MAIL_USE_SSL", False)
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER")

    # Session and security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = env_bool(
        "SESSION_COOKIE_SECURE",
        not env_bool("FLASK_DEBUG", False)
    )
    SESSION_COOKIE_SAMESITE = "Lax"

    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_REFRESH_EACH_REQUEST = True

    REMEMBER_COOKIE_DURATION = timedelta(days=30)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    REMEMBER_COOKIE_SAMESITE = "Lax"

    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = env_int("WTF_CSRF_TIME_LIMIT", 3600)

    # Order settings
    ORDER_ID_PREFIX = os.getenv("ORDER_ID_PREFIX", "SRI")
    INQUIRY_ID_PREFIX = os.getenv("INQUIRY_ID_PREFIX", "INQ")
    PAYMENT_ID_PREFIX = os.getenv("PAYMENT_ID_PREFIX", "PAY")

    # File retention
    PRINT_FILE_RETENTION_HOURS = env_int(
        "PRINT_FILE_RETENTION_HOURS",
        72
    )
    TEMP_FILE_RETENTION_HOURS = env_int(
        "TEMP_FILE_RETENTION_HOURS",
        24
    )
    DOCUMENT_CONVERSION_TIMEOUT = env_int(
        "DOCUMENT_CONVERSION_TIMEOUT",
        30
    )

    # Pagination
    ADMIN_ITEMS_PER_PAGE = env_int("ADMIN_ITEMS_PER_PAGE", 25)
    PUBLIC_ITEMS_PER_PAGE = env_int("PUBLIC_ITEMS_PER_PAGE", 20)

    # Flask
    JSON_SORT_KEYS = False
