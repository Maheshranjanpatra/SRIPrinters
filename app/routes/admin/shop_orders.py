from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.shop_order import ShopOrder
from app.services.admin import audit_action
from app.services.notification import notify_order_status

from . import admin_required

shop_orders_bp = Blueprint(
    "admin_shop_orders", __name__, url_prefix="/admin/shop-orders"
)


@shop_orders_bp.get("/")
@admin_required
def list_orders():
    orders = db.session.scalars(
        select(ShopOrder).order_by(ShopOrder.created_at.desc()).limit(100)
    ).all()

    return render_template(
        "admin/shop_orders.html",
        orders=orders,
        active_page="shop_orders",
    )


@shop_orders_bp.post("/<int:order_id>/status")
@admin_required
def update_status(order_id):
    allowed = {"pending", "confirmed", "processing", "ready", "completed", "cancelled"}
    status = request.form.get("order_status", "").strip().lower()
    order = db.session.get(ShopOrder, order_id)
    if order is None:
        flash("Order not found.", "error")
    elif status not in allowed:
        flash("Invalid order status.", "error")
    else:
        previous = order.order_status
        order.order_status = status
        audit_action(
            "order_status_changed",
            "shop_order",
            order.order_number,
            f"{previous} -> {status}",
            getattr(current_user, "id", None),
        )
        db.session.commit()

        if previous != status:
            notify_order_status(
                order,
                "shop",
                previous_status=previous,
            )

        flash("Order status updated.", "success")
    return redirect(url_for("admin_shop_orders.list_orders"))
