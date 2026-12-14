import os
from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge
from config import Config
from app.models import db
from app.routes import register_blueprints


def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_class)

    # Ensure upload and instance directories exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize SQLAlchemy
    db.init_app(app)

    # Register all page, API, and Telegram webhook blueprints
    register_blueprints(app)

    # Global JSON error handlers for API routes
    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(error):
        max_mb = app.config.get("MAX_CONTENT_LENGTH_MB", 25)
        return (
            jsonify(
                {
                    "success": False,
                    "error": "upload",
                    "message": f"File exceeds the maximum allowed size of {max_mb} MB.",
                }
            ),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"success": False, "error": "not_found", "message": "Endpoint not found."}), 404
        return jsonify({"success": False, "error": "not_found", "message": "Page not found."}), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        db.session.rollback()
        return (
            jsonify(
                {
                    "success": False,
                    "error": "default",
                    "message": "An unexpected server error occurred. Please try again.",
                }
            ),
            500,
        )

    # Create database tables and seed default stationery catalog on first boot
    with app.app_context():
        from app.models import print_order, product, inquiry  # noqa: F401

        db.create_all()
        product.seed_default_products()

    return app
