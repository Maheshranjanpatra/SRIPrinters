from .account import account_bp
from .admin import register_admin_routes
from .contact import contact_bp
from .demo_payment import demo_payment_bp
from .legal import legal_bp
from .main import main_bp
from .payment import payment_bp
from .print import print_bp
from .services import services_bp
from .shop import shop_bp


def register_routes(app):
    blueprints = (
        main_bp,
        legal_bp,
        print_bp,
        shop_bp,
        services_bp,
        contact_bp,
        payment_bp,
        account_bp,
        demo_payment_bp,
    )

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    register_admin_routes(app)
