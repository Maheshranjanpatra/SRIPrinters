from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, literal, or_, select

from app.extensions import db
from app.models.business import Expense, Purchase
from app.models.inquiry import Inquiry
from app.models.inventory import Inventory
from app.models.payment import Payment
from app.models.print_file import PrintFile
from app.models.print_order import PrintOrder
from app.models.product import Product
from app.models.shop_order import ShopOrder
from app.models.shop_order_item import ShopOrderItem
from app.services.admin import audit_action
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
    ).where(Payment.payment_status.in_(("paid", "partially_refunded")))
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
    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week = today - timedelta(days=7)
    month = today.replace(day=1)
    default_start = today - timedelta(days=29)
    start = parse_date(request.args.get("start"), default_start)
    end = parse_date(request.args.get("end"), now)
    if end < start:
        start, end = default_start, now
    end = end.replace(hour=23, minute=59, second=59)

    print_total = order_count(PrintOrder)
    shop_total = order_count(ShopOrder)
    pending = (
        status_count(PrintOrder, "pending")
        + status_count(ShopOrder, "pending")
        + status_count(PrintOrder, "confirmed")
        + status_count(ShopOrder, "confirmed")
    )
    processing = status_count(PrintOrder, "processing") + status_count(
        ShopOrder, "processing"
    )
    completed = status_count(PrintOrder, "completed") + status_count(
        ShopOrder, "completed"
    )
    cancelled = status_count(PrintOrder, "cancelled") + status_count(
        ShopOrder, "cancelled"
    )

    gross_sales = sum_value(
        select(func.coalesce(func.sum(PrintOrder.total_amount), 0)).where(
            PrintOrder.order_status != "cancelled",
            PrintOrder.created_at >= start,
            PrintOrder.created_at <= end,
        )
    ) + sum_value(
        select(func.coalesce(func.sum(ShopOrder.total_amount), 0)).where(
            ShopOrder.order_status != "cancelled",
            ShopOrder.created_at >= start,
            ShopOrder.created_at <= end,
        )
    )
    refunds = sum_value(
        select(func.coalesce(func.sum(Payment.refunded_amount), 0)).where(
            Payment.refunded_amount > 0,
            Payment.refunded_at.is_not(None),
            Payment.refunded_at >= start,
            Payment.refunded_at <= end,
        )
    )
    purchases = sum_value(
        select(func.coalesce(func.sum(Purchase.total_cost), 0)).where(
            Purchase.purchase_date >= start,
            Purchase.purchase_date <= end,
        )
    )
    expenses = sum_value(
        select(func.coalesce(func.sum(Expense.amount), 0)).where(
            Expense.expense_date >= start,
            Expense.expense_date <= end,
        )
    )
    range_paid = paid_revenue(start, end)
    estimated_surplus = range_paid - purchases - expenses

    statistics = {
        "gross_sales": gross_sales,
        "paid_revenue": range_paid,
        "today_revenue": paid_revenue(today, now),
        "week_revenue": paid_revenue(week, now),
        "month_revenue": paid_revenue(month, now),
        "refunds": refunds,
        "print_orders": print_total,
        "shop_orders": shop_total,
        "pending_orders": pending,
        "processing_orders": processing,
        "completed_orders": completed,
        "cancelled_orders": cancelled,
        "pending_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(Payment.payment_status == "pending")
        )
        or 0,
        "verified_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(Payment.payment_status == "paid")
        )
        or 0,
        "refunded_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(Payment.payment_status.in_(("refunded", "partially_refunded")))
        )
        or 0,
        "products": db.session.scalar(select(func.count()).select_from(Product)) or 0,
        "low_stock": db.session.scalar(
            select(func.count())
            .select_from(Inventory)
            .where(Inventory.quantity <= Inventory.reorder_level)
        )
        or 0,
        "inquiries": db.session.scalar(select(func.count()).select_from(Inquiry)) or 0,
        "purchases": purchases,
        "expenses": expenses,
        "estimated_surplus": estimated_surplus,
    }
    status_counts = {
        "pending": pending,
        "processing": processing,
        "completed": completed,
        "cancelled": cancelled,
    }
    payment_counts = {
        status: db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(Payment.payment_status == status)
        )
        or 0
        for status in ("pending", "paid", "failed", "refunded", "partially_refunded")
    }

    paid_at = func.coalesce(Payment.paid_at, Payment.created_at)
    day = func.date(paid_at).label("day")

    revenue_rows = db.session.execute(
        select(
            day,
            func.sum(Payment.amount - Payment.refunded_amount).label("amount"),
        )
        .where(
            Payment.payment_status.in_(("paid", "partially_refunded")),
            paid_at >= start,
            paid_at <= end,
        )
        .group_by(day)
    ).all()

    revenue_by_day = {
        str(row.day): Decimal(str(row.amount or 0)) for row in revenue_rows
    }

    expense_day = func.date(Expense.expense_date).label("day")

    expense_rows = db.session.execute(
        select(
            expense_day,
            func.sum(Expense.amount).label("amount"),
        )
        .where(
            Expense.expense_date >= start,
            Expense.expense_date <= end,
        )
        .group_by(expense_day)
    ).all()

    expense_by_day = {
        str(row.day): Decimal(str(row.amount or 0)) for row in expense_rows
    }

    chart_data = []
    cursor = start.replace(hour=0, minute=0, second=0, microsecond=0)
    while cursor <= end:
        key = cursor.date().isoformat()
        chart_data.append(
            {
                "label": cursor.strftime("%d %b"),
                "revenue": float(revenue_by_day.get(key, 0)),
                "expense": float(expense_by_day.get(key, 0)),
            }
        )
        cursor += timedelta(days=1)

    best_sellers = db.session.execute(
        select(
            ShopOrderItem.product_name,
            func.sum(ShopOrderItem.quantity).label("quantity"),
        )
        .join(ShopOrder, ShopOrder.id == ShopOrderItem.order_id)
        .where(
            ShopOrder.created_at >= start,
            ShopOrder.created_at <= end,
            ShopOrder.order_status != "cancelled",
        )
        .group_by(ShopOrderItem.product_name)
        .order_by(func.sum(ShopOrderItem.quantity).desc())
        .limit(8)
    ).all()

    print_recent = db.session.scalars(
        select(PrintOrder)
        .where(
            PrintOrder.created_at >= start,
            PrintOrder.created_at <= end,
        )
        .order_by(PrintOrder.created_at.desc())
        .limit(5)
    ).all()

    shop_recent = db.session.scalars(
        select(ShopOrder)
        .where(
            ShopOrder.created_at >= start,
            ShopOrder.created_at <= end,
        )
        .order_by(ShopOrder.created_at.desc())
        .limit(5)
    ).all()
    recent = [
        {
            "number": o.order_number,
            "name": o.customer_name,
            "type": "Print",
            "total": o.total_amount,
            "status": o.order_status,
            "date": o.created_at,
        }
        for o in print_recent
    ] + [
        {
            "number": o.order_number,
            "name": o.customer_name,
            "type": "Stationery",
            "total": o.total_amount,
            "status": o.order_status,
            "date": o.created_at,
        }
        for o in shop_recent
    ]
    recent.sort(key=lambda item: item["date"], reverse=True)

    return render_template(
        "admin/dashboard.html",
        statistics=statistics,
        recent=recent[:8],
        chart_data=chart_data,
        best_sellers=[
            {"name": row.product_name, "quantity": row.quantity} for row in best_sellers
        ],
        type_counts={"print": print_total, "stationery": shop_total},
        status_counts=status_counts,
        payment_counts=payment_counts,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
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

    if order_type == "print":
        combined = print_select.subquery()
    elif order_type == "stationery":
        combined = shop_select.subquery()
    else:
        combined = print_select.union_all(shop_select).subquery()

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
