
from pathlib import Path
from flask import Flask

from config import Config
from .extensions import db, migrate, login_manager, csrf, mail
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

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    mail.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    register_routes(app)

    return app
