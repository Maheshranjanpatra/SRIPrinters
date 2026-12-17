
from app.utils.decorators import admin_required

from .auth import auth_bp
from .dashboard import dashboard_bp
from .print_orders import print_orders_bp
from .shop_orders import shop_orders_bp
from .products import products_bp
from .inventory import inventory_bp
from .inquiries import inquiries_bp
from .management import management_bp


def register_admin_routes(app):
    blueprints = (
        auth_bp,
        dashboard_bp,
        print_orders_bp,
        shop_orders_bp,
        products_bp,
        inventory_bp,
        inquiries_bp,
        management_bp
    )

    for blueprint in blueprints:
        app.register_blueprint(blueprint)
