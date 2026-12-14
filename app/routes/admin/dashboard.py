from flask import Blueprint, render_template
from sqlalchemy import func, select

from app.extensions import db
from app.models.print_order import PrintOrder
from app.models.shop_order import ShopOrder
from app.models.product import Product
from app.models.inquiry import Inquiry
from . import admin_required

dashboard_bp = Blueprint("admin_dashboard", __name__, url_prefix="/admin")

@dashboard_bp.get("/")
@admin_required
def dashboard():
    statistics = {
        "print_orders": db.session.scalar(
            select(func.count()).select_from(PrintOrder)
        ),
        "shop_orders": db.session.scalar(
            select(func.count()).select_from(ShopOrder)
        ),
        "products": db.session.scalar(
            select(func.count()).select_from(Product)
        ),
        "inquiries": db.session.scalar(
            select(func.count()).select_from(Inquiry)
        )
    }

    return render_template(
        "admin/dashboard.html",
        statistics=statistics
    )
