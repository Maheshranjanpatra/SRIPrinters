from .admin import register_admin_routes
from .contact import contact_bp
from .legal import legal_bp
from .main import main_bp
from .services import services_bp
from .shop import shop_bp
from .media import media_bp


def register_routes(app):
    blueprints = (
        main_bp,
        legal_bp,
        shop_bp,
        services_bp,
        contact_bp,
        media_bp,
    )

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    register_admin_routes(app)
