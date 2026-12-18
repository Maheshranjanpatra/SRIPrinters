from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, literal, or_, select

from app.extensions import db
from app.models.payment import Payment
from app.models.print_file import PrintFile
from app.models.print_order import PrintOrder
from app.models.product import Product
from app.models.shop_order import ShopOrder
from app.models.service_order import ServiceOrder
from app.services.admin import audit_action
from app.services.notification import notify_order_status
from app.services.payment import record_refund, reject_payment, verify_payment
from app.services.notification import notify_order_status

from . import admin_required

dashboard_bp = Blueprint("admin_dashboard", __name__, url_prefix="/admin")


def parse_date(value, default):
    if not value:
        return default
    try:
        return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return default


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


def order_count(model, status=None, start=None, end=None):
    statement = select(func.count()).select_from(model)
    if status is not None:
        statement = statement.where(model.order_status == status)
    if start is not None:
        statement = statement.where(model.created_at >= start)
    if end is not None:
        statement = statement.where(model.created_at <= end)
    return db.session.scalar(statement) or 0


def status_count(model, status):
    return (
        db.session.scalar(
            select(func.count()).select_from(model).where(model.order_status == status)
        )
        or 0
    )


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
    start = parse_date(request.args.get("start"), None)
    end = parse_date(request.args.get("end"), None)

    print_select = select(
        PrintOrder.id.label("id"),
        literal("print").label("type"),
        PrintOrder.order_number.label("number"),
        PrintOrder.customer_name.label("customer"),
        PrintOrder.customer_phone.label("phone"),
        PrintOrder.customer_email.label("email"),
        PrintOrder.created_at.label("created_at"),
        PrintOrder.total_amount.label("total"),
        PrintOrder.payment_status.label("payment"),
        PrintOrder.order_status.label("status"),
    )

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

    if order_type == "print":
        combined = print_select.subquery()
    elif order_type == "stationery":
        combined = shop_select.subquery()
    elif order_type == "service":
        combined = service_select.subquery()
    else:
        combined = print_select.union_all(shop_select, service_select).subquery()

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
        statement = statement.where(
            combined.c.created_at
            <= end.replace(
                hour=23,
                minute=59,
                second=59,
            )
        )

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
    if order_type == "print":
        order = db.session.get(PrintOrder, order_id)
    elif order_type == "stationery":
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
    if order_type == "print":
        order = db.session.get(PrintOrder, order_id)
        if order is None:
            abort(404)
        files = db.session.scalars(
            select(PrintFile).where(PrintFile.order_id == order.id)
        ).all()
        payment = db.session.scalar(
            select(Payment).where(Payment.print_order_id == order.id)
        )
        items = []
    elif order_type == "stationery":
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
            )
        elif action == "reject":
            reject_payment(
                payment_id,
                getattr(current_user, "id"),
                request.form.get("note") or "Rejected by administrator",
            )
        elif action == "refund":
            record_refund(
                payment_id,
                getattr(current_user, "id"),
                request.form.get("amount"),
                request.form.get("note") or None,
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
        flash("Payment updated.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin payment update failed")
        flash("Unable to update payment.", "error")

    payment = db.session.get(Payment, payment_id)
    order = payment.print_order if payment and payment.print_order else None
    order_type = "print"
    if payment and payment.shop_order:
        order = payment.shop_order
        order_type = "stationery"
    if order is None:
        return redirect(url_for("admin_dashboard.orders"))
    return redirect(
        url_for(
            "admin_dashboard.order_detail",
            order_type=order_type,
            order_id=order.id,
        )
    )
