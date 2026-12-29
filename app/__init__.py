import os

from flask import Flask, redirect, request, session, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config

from .errors import register_error_handlers
from .extensions import csrf, db, login_manager, migrate
from .routes import register_routes


def create_app(config=None):
    app = Flask(
        __name__,
        instance_relative_config=True,
    )

    app.config.from_object(Config)

    if config:
        app.config.update(config)

    if (
        not app.config.get("TESTING")
        and not app.config.get("DEBUG")
        and not os.getenv("DATABASE_URL", "").strip()
    ):
        raise RuntimeError("DATABASE_URL is required in production.")

    from app.utils.images import media_url

    app.add_template_filter(media_url, "media_url")

    database_uri = str(app.config.get("SQLALCHEMY_DATABASE_URI") or "")
    if database_uri.startswith(("postgresql://", "postgresql+psycopg://")):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "pool_pre_ping": True,
            "connect_args": {"prepare_threshold": None},
        }

    if app.config.get("TRUST_PROXY"):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    if not app.config.get("TESTING") and not app.config.get("DEBUG"):
        if not app.config.get("ADMIN_PASSWORD_HASH"):
            raise RuntimeError(
                "Administrator credentials are missing. Configure ADMIN_USERNAME and ADMIN_PASSWORD_HASH."
            )
        if not app.config.get("ADMIN_USERNAME"):
            raise RuntimeError(
                "ADMIN_USERNAME is required for administrator authentication."
            )

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is missing. Configure it in your .env file.")

    # Register every model with SQLAlchemy.
    from . import models

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.session_protection = "basic"
    csrf.init_app(app)
    # Keep the admin login as the default for admin-protected routes.
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @login_manager.unauthorized_handler
    def handle_unauthorized():
        if request.path.startswith("/admin/"):
            if session.pop("admin_logged_out", False):
                return redirect(url_for("main.home"))

        return redirect(url_for("auth.login"))

    register_routes(app)
    register_error_handlers(app)

    @app.context_processor
    def inject_website_config():
        from app.services.settings import get_website_setting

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
            "HERO_TITLE": "hero_title",
            "HERO_SUBTITLE": "hero_subtitle",
            "FOOTER_TEXT": "footer_text",
            "GOOGLE_REVIEWS_WIDGET_ID": "google_reviews_widget_id",
        }

        for config_key, setting_key in setting_mapping.items():
            website_config[config_key] = get_website_setting(
                setting_key,
                app.config.get(config_key, ""),
            ) or app.config.get(config_key, "")

        return {"website_config": website_config}

    @app.before_request
    def enforce_admin_session_idle_timeout():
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
        # Elfsight (Google Reviews widget) is allowed on the home page only
        elfsight = (
            " https://elfsightcdn.com https://*.elfsightcdn.com https://*.elfsight.com"
            if request.path == "/"
            else ""
        )
        b2_endpoint = app.config.get("B2_ENDPOINT", "")
        b2_source = f" {b2_endpoint}" if b2_endpoint else ""
        response.headers["Content-Security-Policy"] = (
            f"default-src 'self'; img-src 'self' data: https:{b2_source}; "
            f"style-src 'self' 'unsafe-inline' https://unpkg.com https://fonts.googleapis.com{elfsight}; "
            f"script-src 'self' 'unsafe-inline' https://unpkg.com{elfsight}; "
            f"font-src 'self' https://fonts.gstatic.com data:{elfsight}; "
            f"connect-src 'self'{elfsight}; "
            f"frame-src 'self'{elfsight}"
        )

        if request.path == "/admin" or request.path.startswith("/admin/"):
            response.headers["Cache-Control"] = (
                "no-store, no-cache, must-revalidate, max-age=0, private"
            )
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"

        return response

    return app
