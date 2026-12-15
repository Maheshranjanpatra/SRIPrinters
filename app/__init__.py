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
