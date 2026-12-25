from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, literal, or_, select

from app.extensions import db
from app.models.payment import Payment
from app.models.shop_order import ShopOrder
from app.models.service_order import ServiceOrder
from app.services.admin import audit_action
from app.services.notification import notify_order_status, notify_payment_status
from app.services.payment import record_refund, reject_payment, verify_payment

from . import admin_required

dashboard_bp = Blueprint("admin_dashboard", __name__, url_prefix="/admin")


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise ValueError("Enter valid date filters.")


def sum_value(statement):
    return Decimal(str(db.session.scalar(statement) or 0))


def paid_revenue(start=None, end=None):
    paid_at = func.coalesce(Payment.paid_at, Payment.created_at)
    statement = select(
        func.coalesce(func.sum(Payment.amount - Payment.refunded_amount), 0)
    ).where(Payment.payment_status.in_(("paid", "partially_refunded", "refunded")))
    if start is not None:
        statement = statement.where(paid_at >= start)
    if end is not None:
        statement = statement.where(paid_at <= end)
    return sum_value(statement)


@dashboard_bp.get("/")
@admin_required
def dashboard():
    return render_template(
        "admin/dashboard.html",
        total_revenue=paid_revenue(),
        active_page="dashboard",
    )


@dashboard_bp.get("/orders")
@admin_required
def orders():
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = 25
    search = request.args.get("search", "").strip()
    order_type = request.args.get("type", "all").lower()
    order_status = request.args.get("status", "all").lower()
    payment_status = request.args.get("payment", "all").lower()
    try:
        start = parse_date(request.args.get("start"))
        end = parse_date(request.args.get("end"))
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("admin_dashboard.orders"))

    if start is not None and end is not None and end < start:
        flash("The end date cannot be earlier than the start date.", "error")
        return redirect(url_for("admin_dashboard.orders"))

    shop_select = select(
        ShopOrder.id.label("id"),
        literal("stationery").label("type"),
        ShopOrder.order_number.label("number"),
        ShopOrder.customer_name.label("customer"),
        ShopOrder.customer_phone.label("phone"),
        ShopOrder.customer_email.label("email"),
        ShopOrder.created_at.label("created_at"),
        ShopOrder.total_amount.label("total"),
        ShopOrder.payment_status.label("payment"),
        ShopOrder.order_status.label("status"),
    )

    service_select = select(
        ServiceOrder.id.label("id"),
        literal("service").label("type"),
        ServiceOrder.order_number.label("number"),
        ServiceOrder.customer_name.label("customer"),
        ServiceOrder.customer_phone.label("phone"),
        ServiceOrder.customer_email.label("email"),
        ServiceOrder.created_at.label("created_at"),
        ServiceOrder.total_amount.label("total"),
        ServiceOrder.payment_status.label("payment"),
        ServiceOrder.order_status.label("status"),
    )

    if order_type == "stationery":
        combined = shop_select.subquery()
    elif order_type == "service":
        combined = service_select.subquery()
    elif order_type == "all":
        combined = shop_select.union_all(service_select).subquery()
    else:
        abort(404)

    statement = select(combined.c)

    if search:
        statement = statement.where(
            or_(
                combined.c.number.ilike(f"%{search}%"),
                combined.c.customer.ilike(f"%{search}%"),
                combined.c.phone.ilike(f"%{search}%"),
                combined.c.email.ilike(f"%{search}%"),
            )
        )

    if order_status != "all":
        statement = statement.where(combined.c.status == order_status)

    if payment_status != "all":
        statement = statement.where(combined.c.payment == payment_status)

    if start is not None:
        statement = statement.where(combined.c.created_at >= start)

    if end is not None:
        statement = statement.where(combined.c.created_at < end + timedelta(days=1))

    total = (
        db.session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    )

    order_rows = (
        db.session.execute(
            statement.order_by(combined.c.created_at.desc())
            .limit(per_page)
            .offset((page - 1) * per_page)
        )
        .mappings()
        .all()
    )

    total_pages = (total + per_page - 1) // per_page

    pagination = SimpleNamespace(
        items=[dict(row) for row in order_rows],
        page=page,
        pages=total_pages,
        has_prev=page > 1,
        prev_num=page - 1 if page > 1 else None,
        has_next=page < total_pages,
        next_num=page + 1 if page < total_pages else None,
    )

    return render_template(
        "admin/orders.html",
        pagination=pagination,
        search=search,
        order_type=order_type,
        order_status=order_status,
        payment_status=payment_status,
        start=request.args.get("start", ""),
        end=request.args.get("end", ""),
        active_page="orders",
    )


@dashboard_bp.post("/orders/<string:order_type>/<int:order_id>/status")
@admin_required
def update_order_status(order_type, order_id):
    allowed = {"pending", "confirmed", "processing", "ready", "completed", "cancelled"}
    status = request.form.get("order_status", "").strip().lower()
    if order_type == "stationery":
        order = db.session.get(ShopOrder, order_id)
    elif order_type == "service":
        order = db.session.get(ServiceOrder, order_id)
    else:
        abort(404)

    if order is None:
        abort(404)
    if status not in allowed:
        flash("Invalid order status.", "error")
    else:
        previous = order.order_status
        order.order_status = status
        audit_action(
            "order_status_changed",
            f"{order_type}_order",
            order.order_number,
            f"{previous} -> {status}",
            getattr(current_user, "id", None),
        )
        db.session.commit()

        if previous != status:
            notify_order_status(
                order,
                order_type,
                previous_status=previous,
            )

        flash("Order status updated.", "success")
    return redirect(request.referrer or url_for("admin_dashboard.orders"))


@dashboard_bp.get("/orders/<string:order_type>/<int:order_id>")
@admin_required
def order_detail(order_type, order_id):
    if order_type == "stationery":
        order = db.session.get(ShopOrder, order_id)
        if order is None:
            abort(404)
        files = []
        payment = db.session.scalar(
            select(Payment).where(Payment.shop_order_id == order.id)
        )
        items = order.items
    elif order_type == "service":
        order = db.session.get(ServiceOrder, order_id)
        if order is None:
            abort(404)
        files = []
        payment = None
        items = []
    else:
        abort(404)

    return render_template(
        "admin/order_detail.html",
        order=order,
        order_type=order_type,
        files=files,
        payment=payment,
        items=items,
        active_page="orders",
    )


@dashboard_bp.post("/orders/payments/<int:payment_id>/<string:action>")
@admin_required
def payment_action(payment_id, action):
    try:
        if action == "verify":
            verify_payment(
                payment_id,
                getattr(current_user, "id"),
                request.form.get("transaction_id") or None,
                request.form.get("note") or None,
                commit=False,
            )
        elif action == "reject":
            reject_payment(
                payment_id,
                getattr(current_user, "id"),
                request.form.get("note") or "Rejected by administrator",
                commit=False,
            )
        elif action == "refund":
            record_refund(
                payment_id,
                getattr(current_user, "id"),
                request.form.get("amount"),
                request.form.get("note") or None,
                commit=False,
            )
        else:
            raise ValueError("Invalid payment action.")
        audit_action(
            f"payment_{action}",
            "payment",
            payment_id,
            request.form.get("note"),
            getattr(current_user, "id", None),
        )
        db.session.commit()
        payment = db.session.get(Payment, payment_id)
        order = payment.shop_order if payment else None
        if order is not None:
            try:
                notify_payment_status(order, payment)
            except Exception:
                current_app.logger.exception("Payment notification failed")
        flash("Payment updated.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin payment update failed")
        flash("Unable to update payment.", "error")

    payment = db.session.get(Payment, payment_id)
    if payment is None or payment.shop_order is None:
        return redirect(url_for("admin_dashboard.orders"))
    return redirect(
        url_for(
            "admin_dashboard.order_detail",
            order_type="stationery",
            order_id=payment.shop_order.id,
        )
    )
