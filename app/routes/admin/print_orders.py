from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.print_order import PrintOrder
from . import admin_required
from app.services.admin import audit_action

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
        orders=orders,
        active_page="print_orders",
    )


@print_orders_bp.post("/<int:order_id>/status")
@admin_required
def update_status(order_id):
    allowed = {"pending", "confirmed", "processing", "ready", "completed", "cancelled"}
    status = request.form.get("order_status", "").strip().lower()
    order = db.session.get(PrintOrder, order_id)
    if order is None:
        flash("Order not found.", "error")
    elif status not in allowed:
        flash("Invalid order status.", "error")
    else:
        previous = order.order_status
        order.order_status = status
        audit_action(
            "order_status_changed",
            "print_order",
            order.order_number,
            f"{previous} -> {status}",
            getattr(current_user, "id", None),
        )
        db.session.commit()
        flash("Order status updated.", "success")
    return redirect(url_for("admin_print_orders.list_orders"))
