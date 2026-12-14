from functools import wraps
from flask import abort
from flask_login import current_user, login_required

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not current_user.is_active:
            abort(403)
        return view(*args, **kwargs)
    return wrapped_view

from .auth import auth_bp
from .dashboard import dashboard_bp
from .print_orders import print_orders_bp
from .shop_orders import shop_orders_bp
from .products import products_bp
from .inventory import inventory_bp
from .inquiries import inquiries_bp
from .settings import settings_bp

def register_admin_routes(app):
    blueprints = (
        auth_bp,
        dashboard_bp,
        print_orders_bp,
        shop_orders_bp,
        products_bp,
        inventory_bp,
        inquiries_bp,
        settings_bp
    )
    for blueprint in blueprints:
        app.register_blueprint(blueprint)
