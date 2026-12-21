from pathlib import Path

from flask import Flask, abort, redirect, request, send_file, session, url_for
from markupsafe import escape

from config import Config

from .extensions import csrf, db, login_manager, mail, migrate, oauth
from .routes import register_routes


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(Config)

    if config:
        app.config.update(config)

    if not app.config.get("TESTING") and not app.config.get("DEBUG"):
        if not app.config.get("ADMIN_PASSWORD_HASH") and not app.config.get(
            "ADMIN_PASSWORD"
        ):
            raise RuntimeError(
                "Administrator credentials are missing. Configure ADMIN_USERNAME and ADMIN_PASSWORD_HASH or ADMIN_PASSWORD."
            )
        if not app.config.get("ADMIN_USERNAME"):
            raise RuntimeError(
                "ADMIN_USERNAME is required for administrator authentication."
            )

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is missing. Configure it in your .env file.")

    provider = str(app.config.get("DELIVERY_ROUTING_PROVIDER", "local")).strip().lower()
    if provider not in {"local", "google"}:
        raise RuntimeError("DELIVERY_ROUTING_PROVIDER must be 'local' or 'google'.")

    numeric_delivery_settings = (
        ("DELIVERY_MAX_DISTANCE_KM", 0),
        ("DELIVERY_ROUTING_TIMEOUT", 0),
        ("DELIVERY_LOCAL_ROAD_FACTOR", 0),
        ("DELIVERY_LOCAL_AVERAGE_SPEED_KMH", 0),
        ("DELIVERY_BASE_PRICE", -1),
        ("DELIVERY_PRICE_PER_KM", -1),
    )
    for setting_name, minimum in numeric_delivery_settings:
        value = app.config.get(setting_name)
        if not isinstance(value, (int, float)):
            raise RuntimeError(f"{setting_name} must be a number.")
        if value != value or value in (float("inf"), float("-inf")):
            raise RuntimeError(f"{setting_name} must be finite.")
        if value <= minimum:
            raise RuntimeError(f"{setting_name} must be greater than {minimum}.")

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    storage_directories = (
        app.config["PRINT_FILES_FOLDER"],
        app.config["PRODUCT_IMAGES_FOLDER"],
        app.config["TEMPORARY_FOLDER"],
    )

    for directory in storage_directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

    # Register every model with SQLAlchemy.
    from . import models

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.session_protection = "basic"
    csrf.init_app(app)
    mail.init_app(app)
    oauth.init_app(app)

    # Keep the admin login as the default for admin-protected routes.
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @login_manager.unauthorized_handler
    def handle_unauthorized():
        if request.blueprint == "account":
            return redirect(url_for("account.login", next=request.url))

        if request.path.startswith("/admin/"):
            if session.pop("admin_logged_out", False):
                return redirect(url_for("main.home"))

        return redirect(url_for("auth.login"))

    # Register Google OAuth only when credentials are configured.
    if app.config.get("GOOGLE_CLIENT_ID") and app.config.get("GOOGLE_CLIENT_SECRET"):
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url=(
                "https://accounts.google.com/.well-known/openid-configuration"
            ),
            client_kwargs={"scope": "openid email profile"},
        )

    register_routes(app)

    @app.context_processor
    def inject_website_config():
        from app.services.settings import (
            get_numeric_setting,
            get_website_setting,
        )

        website_config = dict(app.config)

        setting_mapping = {
            "SHOP_NAME": "shop_name",
            "SHOP_TAGLINE": "shop_tagline",
            "SHOP_PHONE": "shop_phone",
            "SHOP_PHONE_RAW": "shop_phone_raw",
            "SHOP_WHATSAPP_NUMBER": "shop_whatsapp_number",
            "SHOP_WHATSAPP_DISPLAY": "shop_whatsapp_display",
            "SHOP_EMAIL": "shop_email",
            "SHOP_INSTAGRAM_HANDLE": "shop_instagram_handle",
            "SHOP_INSTAGRAM_URL": "shop_instagram_url",
            "SHOP_ADDRESS": "shop_address",
            "SHOP_MAP_URL": "shop_map_url",
        }

        for config_key, setting_key in setting_mapping.items():
            website_config[config_key] = get_website_setting(
                setting_key,
                app.config.get(config_key, ""),
            )

        website_config["PRICE_BW_PER_PAGE"] = float(
            get_numeric_setting(
                "price_bw_per_page",
                app.config["PRICE_BW_PER_PAGE"],
            )
        )

        website_config["PRICE_COLOR_PER_PAGE"] = float(
            get_numeric_setting(
                "price_color_per_page",
                app.config["PRICE_COLOR_PER_PAGE"],
            )
        )

        return {"website_config": website_config}

    @app.get("/product-images/<path:filename>")
    @app.get("/storage/product_images/<path:filename>")
    def product_image(filename):
        from app.utils.file_utils import resolve_storage_path

        try:
            file_path = resolve_storage_path(
                app.config["PRODUCT_IMAGES_FOLDER"], filename
            )
        except ValueError:
            abort(404)

        if not file_path.is_file():
            abort(404)

        return send_file(file_path)

    @app.before_request
    def enforce_admin_session_idle_timeout():
        if (
            request.path.startswith("/admin")
            or request.path.startswith("/static")
            or request.path.startswith("/storage")
        ):
            pass
        else:
            from app.services.settings import get_website_setting

            maintenance = get_website_setting("maintenance_mode", "false")
            if str(maintenance).strip().lower() in {"1", "true", "yes", "on"}:
                if not request.path.startswith("/admin"):
                    message = get_website_setting(
                        "maintenance_message", "The website is temporarily unavailable."
                    )
                    return (
                        "<!doctype html><html><body style='font-family:sans-serif;padding:48px;text-align:center'><h1>Temporarily unavailable</h1><p>"
                        + str(escape(message))
                        + "</p></body></html>",
                        503,
                    )

        if "admin_last_activity" not in session:
            return None

        import time

        idle_seconds = int(app.config["ADMIN_SESSION_IDLE_MINUTES"]) * 60
        last_activity = float(session.get("admin_last_activity") or 0)
        if last_activity and time.time() - last_activity > idle_seconds:
            session.clear()
            return redirect(url_for("auth.login"))
        session["admin_last_activity"] = time.time()
        return None

    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "geolocation=(self), camera=(), microphone=()"
        )
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data: https:; "
            "style-src 'self' 'unsafe-inline' https://unpkg.com https://fonts.googleapis.com; "
            "script-src 'self' 'unsafe-inline' https://unpkg.com; "
            "font-src 'self' https://fonts.gstatic.com data:"
        )

        if request.path == "/admin" or request.path.startswith("/admin/"):
            response.headers["Cache-Control"] = (
                "no-store, no-cache, must-revalidate, max-age=0, private"
            )
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"

        return response

    return app
