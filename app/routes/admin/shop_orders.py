from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.shop_order import ShopOrder
from . import admin_required

shop_orders_bp = Blueprint(
    "admin_shop_orders",
    __name__,
    url_prefix="/admin/shop-orders"
)

@shop_orders_bp.get("/")
@admin_required
def list_orders():
    orders = db.session.scalars(
        select(ShopOrder)
        .order_by(ShopOrder.created_at.desc())
        .limit(100)
    ).all()

    return render_template(
        "admin/shop_orders.html",
        orders=orders
    )
