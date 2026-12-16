from pathlib import Path

from flask import Flask, request, redirect, url_for

from config import Config
from .extensions import db, migrate, login_manager, csrf, mail, oauth
from .routes import register_routes


def create_app(config=None):
    app = Flask(
        __name__,
        instance_relative_config=True
    )

    app.config.from_object(Config)

    if config:
        app.config.update(config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY is missing. Configure it in your .env file."
        )

    provider = str(app.config.get("DELIVERY_ROUTING_PROVIDER", "local")).strip().lower()
    if provider not in {"local", "google"}:
        raise RuntimeError(
            "DELIVERY_ROUTING_PROVIDER must be 'local' or 'google'."
        )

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
        app.config["TEMPORARY_FOLDER"]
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
            return redirect(
                url_for("account.login", next=request.url)
            )

        return redirect(
            url_for("auth.login", next=request.url)
        )

    # Register Google OAuth only when credentials are configured.
    if (
        app.config.get("GOOGLE_CLIENT_ID")
        and app.config.get("GOOGLE_CLIENT_SECRET")
    ):
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url=(
                "https://accounts.google.com/.well-known/openid-configuration"
            ),
            client_kwargs={
                "scope": "openid email profile"
            }
        )

    register_routes(app)

    return app
