from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.print_order import PrintOrder
from . import admin_required

print_orders_bp = Blueprint(
    "admin_print_orders",
    __name__,
    url_prefix="/admin/print-orders"
)

@print_orders_bp.get("/")
@admin_required
def list_orders():
    orders = db.session.scalars(
        select(PrintOrder)
        .order_by(PrintOrder.created_at.desc())
        .limit(100)
    ).all()

    return render_template(
        "admin/print_orders.html",
        orders=orders
    )
