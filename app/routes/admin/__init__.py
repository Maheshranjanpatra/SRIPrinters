from app.utils.decorators import admin_required

from .auth import auth_bp
from .dashboard import dashboard_bp
from .products import products_bp
from .services import admin_services_bp
from .settings import settings_bp
from .banners import admin_banners_bp


def register_admin_routes(app):
    blueprints = (
        auth_bp,
        dashboard_bp,
        products_bp,
        admin_services_bp,
        settings_bp,
        admin_banners_bp,
    )

    for blueprint in blueprints:
        app.register_blueprint(blueprint)
