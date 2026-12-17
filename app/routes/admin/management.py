import csv
import io
import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from flask import (
    Blueprint,
    Response,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user
from sqlalchemy import func, or_, select

from app.extensions import db
from app.models.announcement import Announcement
from app.models.business import BusinessService, Expense, Purchase, WebsiteSetting
from app.models.payment import Payment
from app.models.print_order import PrintOrder
from app.models.product import Product
from app.models.shop_order import ShopOrder
from app.services.admin import audit_action
from app.services.inventory import adjust_stock
from app.services.payment import record_refund, reject_payment, verify_payment
from app.utils.images import delete_image, save_image

from . import admin_required

management_bp = Blueprint("admin_management", __name__, url_prefix="/admin")


def slugify(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-") or "item"


def parse_decimal(value, name):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid {name}.")
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"Invalid {name}.")
    return amount.quantize(Decimal("0.01"))


def parse_report_date(value, default):
    if not value:
        return default
    try:
        return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return default


@management_bp.route("/payments")
@admin_required
def payments():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "all").lower()
    statement = select(Payment)
    if search:
        statement = statement.where(
            or_(
                Payment.payment_number.ilike(f"%{search}%"),
                Payment.transaction_id.ilike(f"%{search}%"),
                Payment.shop_order.has(ShopOrder.order_number.ilike(f"%{search}%")),
                Payment.print_order.has(PrintOrder.order_number.ilike(f"%{search}%")),
            )
        )
    if status != "all":
        statement = statement.where(Payment.payment_status == status)
    pagination = db.paginate(
        statement.order_by(Payment.created_at.desc()),
        page=request.args.get("page", 1, type=int),
        per_page=25,
        error_out=False,
    )
    return render_template(
        "admin/management.html",
        section="payments",
        records=pagination.items,
        pagination=pagination,
        search=search,
        status=status,
        active_page="payments",
    )


@management_bp.post("/payments/<int:payment_id>/<string:action>")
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
        flash("Unable to update payment.", "error")
    return redirect(url_for("admin_management.payments"))


@management_bp.route("/services", methods=["GET", "POST"])
@admin_required
def services():
    new_image_path = None
    old_image_path = None
    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            if not name:
                raise ValueError("Service name is required.")
            service_id = request.form.get("id")
            service = (
                db.session.get(BusinessService, int(service_id)) if service_id else None
            )
            if service is None:
                service = BusinessService(name=name, slug=slugify(name))
                db.session.add(service)
            else:
                old_image_path = service.image_path
            base_slug = slugify(name)
            slug = base_slug
            suffix = 2
            while db.session.scalar(
                select(BusinessService).where(
                    BusinessService.slug == slug, BusinessService.id != service.id
                )
            ):
                slug = f"{base_slug}-{suffix}"
                suffix += 1
            service.slug = slug
            service.name = name
            service.description = request.form.get("description", "").strip() or None
            service.price_label = request.form.get("price_label", "").strip() or None
            service.required_documents = (
                request.form.get("required_documents", "").strip() or None
            )
            service.is_active = request.form.get("is_active") == "on"
            service.display_order = int(request.form.get("display_order", "0"))
            destination = save_image(
                request.files.get("image"), current_app.config["PRODUCT_IMAGES_FOLDER"]
            )
            if destination:
                new_image_path = f"/product-images/{destination.name}"
                service.image_path = new_image_path
            audit_action(
                "service_saved",
                "service",
                service.id,
                name,
                getattr(current_user, "id", None),
            )
            db.session.commit()
            if old_image_path and old_image_path != new_image_path:
                referenced = db.session.scalar(
                    select(BusinessService).where(
                        BusinessService.image_path == old_image_path
                    )
                )
                if referenced is None:
                    delete_image(
                        current_app.config["PRODUCT_IMAGES_FOLDER"], old_image_path
                    )
            flash("Service saved.", "success")
        except (ValueError, Exception) as exc:
            db.session.rollback()
            if new_image_path:
                delete_image(
                    current_app.config["PRODUCT_IMAGES_FOLDER"], new_image_path
                )
            flash(
                str(exc) if isinstance(exc, ValueError) else "Unable to save service.",
                "error",
            )
    records = db.session.scalars(
        select(BusinessService).order_by(
            BusinessService.display_order.asc(), BusinessService.name.asc()
        )
    ).all()
    return render_template(
        "admin/management.html",
        section="services",
        records=records,
        active_page="services",
    )


@management_bp.post("/services/<int:service_id>/delete")
@admin_required
def delete_service(service_id):
    service = db.session.get(BusinessService, service_id)
    if service:
        service.is_active = False
        audit_action(
            "service_archived",
            "service",
            service.id,
            service.name,
            getattr(current_user, "id", None),
        )
        db.session.commit()
        flash("Service archived.", "success")
    return redirect(url_for("admin_management.services"))


@management_bp.route("/announcements", methods=["GET", "POST"])
@admin_required
def announcements():
    new_image_path = None
    old_image_path = None
    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()
            if not title or not content:
                raise ValueError("Title and content are required.")
            announcement_id = request.form.get("id")
            announcement = (
                db.session.get(Announcement, int(announcement_id))
                if announcement_id
                else None
            )
            if announcement is None:
                announcement = Announcement(
                    slug=slugify(title), title=title, content=content
                )
                db.session.add(announcement)
            else:
                old_image_path = announcement.image_path
            announcement.title = title
            announcement.content = content
            announcement.announcement_type = request.form.get(
                "announcement_type", "general"
            )
            link_url = request.form.get("link_url", "").strip() or None
            if link_url:
                parsed = urlparse(link_url)
                if not (
                    (parsed.scheme in {"http", "https"} and parsed.netloc)
                    or (link_url.startswith("/") and not link_url.startswith("//"))
                ):
                    raise ValueError("Enter a safe HTTP(S) or relative link.")
            announcement.link_url = link_url
            announcement.is_active = request.form.get("is_active") == "on"
            announcement.is_pinned = request.form.get("is_pinned") == "on"
            starts = request.form.get("starts_at")
            ends = request.form.get("ends_at")
            announcement.starts_at = datetime.fromisoformat(starts) if starts else None
            announcement.ends_at = datetime.fromisoformat(ends) if ends else None
            if announcement.starts_at and announcement.starts_at.tzinfo is None:
                announcement.starts_at = announcement.starts_at.replace(
                    tzinfo=timezone.utc
                )
            if announcement.ends_at and announcement.ends_at.tzinfo is None:
                announcement.ends_at = announcement.ends_at.replace(tzinfo=timezone.utc)
            if (
                announcement.starts_at
                and announcement.ends_at
                and announcement.ends_at < announcement.starts_at
            ):
                raise ValueError("End date cannot be before start date.")
            base_slug = slugify(title)
            slug = base_slug
            suffix = 2
            while db.session.scalar(
                select(Announcement).where(
                    Announcement.slug == slug, Announcement.id != announcement.id
                )
            ):
                slug = f"{base_slug}-{suffix}"
                suffix += 1
            announcement.slug = slug
            announcement.created_by = getattr(current_user, "id", None)
            destination = save_image(
                request.files.get("image"), current_app.config["PRODUCT_IMAGES_FOLDER"]
            )
            if destination:
                new_image_path = f"/product-images/{destination.name}"
                announcement.image_path = new_image_path
            audit_action(
                "announcement_saved",
                "announcement",
                announcement.id,
                title,
                getattr(current_user, "id", None),
            )
            db.session.commit()
            if old_image_path and old_image_path != new_image_path:
                referenced = db.session.scalar(
                    select(Announcement).where(
                        Announcement.image_path == old_image_path
                    )
                )
                if referenced is None:
                    delete_image(
                        current_app.config["PRODUCT_IMAGES_FOLDER"], old_image_path
                    )
            flash("Announcement saved.", "success")
        except (ValueError, Exception) as exc:
            db.session.rollback()
            if new_image_path:
                delete_image(
                    current_app.config["PRODUCT_IMAGES_FOLDER"], new_image_path
                )
            flash(
                str(exc)
                if isinstance(exc, ValueError)
                else "Unable to save announcement.",
                "error",
            )
    records = db.session.scalars(
        select(Announcement).order_by(Announcement.created_at.desc())
    ).all()
    return render_template(
        "admin/management.html",
        section="announcements",
        records=records,
        active_page="announcements",
    )


@management_bp.post("/announcements/<int:announcement_id>/delete")
@admin_required
def delete_announcement(announcement_id):
    announcement = db.session.get(Announcement, announcement_id)
    if announcement:
        announcement.is_active = False
        audit_action(
            "announcement_archived",
            "announcement",
            announcement.id,
            announcement.title,
            getattr(current_user, "id", None),
        )
        db.session.commit()
        flash("Announcement archived.", "success")
    return redirect(url_for("admin_management.announcements"))


@management_bp.route("/purchases", methods=["GET", "POST"])
@admin_required
def purchases():
    if request.method == "POST":
        try:
            supplier = request.form.get("supplier_name", "").strip()
            description = request.form.get("description", "").strip()
            quantity = int(request.form.get("quantity", "1"))
            unit_cost = parse_decimal(request.form.get("unit_cost", "0"), "unit cost")
            if not supplier or not description or quantity < 1:
                raise ValueError("Supplier, description and quantity are required.")
            purchase_date = (
                datetime.fromisoformat(request.form.get("purchase_date"))
                if request.form.get("purchase_date")
                else datetime.now(timezone.utc)
            )
            product_id = request.form.get("product_id", "").strip()
            product_id = int(product_id) if product_id else None
            purchase_number = (
                f"PUR-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
            )
            purchase = Purchase(
                purchase_number=purchase_number,
                product_id=product_id,
                purchase_date=purchase_date,
                supplier_name=supplier,
                description=description,
                category=request.form.get("category", "supplies"),
                quantity=quantity,
                unit_cost=unit_cost,
                total_cost=(unit_cost * quantity).quantize(Decimal("0.01")),
                notes=request.form.get("notes", "").strip() or None,
                created_by=getattr(current_user, "id", None),
            )
            db.session.add(purchase)
            if product_id:
                product = db.session.get(Product, product_id)
                if product is None:
                    raise ValueError("Select a valid inventory product.")
                adjust_stock(
                    product_id,
                    quantity,
                    movement_type="purchase",
                    reference=purchase_number,
                    note=f"Purchase {purchase_number}",
                    commit=False,
                )
            audit_action(
                "purchase_created",
                "purchase",
                purchase.purchase_number,
                description,
                getattr(current_user, "id", None),
            )
            db.session.commit()
            flash("Purchase recorded.", "success")
        except (ValueError, Exception) as exc:
            db.session.rollback()
            flash(
                str(exc)
                if isinstance(exc, ValueError)
                else "Unable to record purchase.",
                "error",
            )
    records = db.session.scalars(
        select(Purchase).order_by(Purchase.purchase_date.desc())
    ).all()
    products = db.session.scalars(
        select(Product).where(Product.is_active.is_(True)).order_by(Product.name.asc())
    ).all()
    return render_template(
        "admin/management.html",
        section="purchases",
        records=records,
        products=products,
        active_page="purchases",
    )


@management_bp.route("/expenses", methods=["GET", "POST"])
@admin_required
def expenses():
    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()
            amount = parse_decimal(request.form.get("amount", "0"), "expense amount")
            if not title or amount <= 0:
                raise ValueError("Title and a positive amount are required.")
            expense_date = (
                datetime.fromisoformat(request.form.get("expense_date"))
                if request.form.get("expense_date")
                else datetime.now(timezone.utc)
            )
            expense = Expense(
                title=title,
                category=request.form.get("category", "other"),
                amount=amount,
                expense_date=expense_date,
                payment_method=request.form.get("payment_method", "cash"),
                description=request.form.get("description", "").strip() or None,
                created_by=getattr(current_user, "id", None),
            )
            db.session.add(expense)
            audit_action(
                "expense_created",
                "expense",
                None,
                title,
                getattr(current_user, "id", None),
            )
            db.session.commit()
            flash("Expense recorded.", "success")
        except (ValueError, Exception) as exc:
            db.session.rollback()
            flash(
                str(exc)
                if isinstance(exc, ValueError)
                else "Unable to record expense.",
                "error",
            )
    records = db.session.scalars(
        select(Expense).order_by(Expense.expense_date.desc())
    ).all()
    return render_template(
        "admin/management.html",
        section="expenses",
        records=records,
        active_page="expenses",
    )


@management_bp.route("/reports")
@admin_required
def reports():
    now = datetime.now(timezone.utc)
    start = parse_report_date(
        request.args.get("start"),
        now.replace(day=1, hour=0, minute=0, second=0, microsecond=0),
    )
    end = parse_report_date(request.args.get("end"), now)
    if end < start:
        start, end = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0), now
    end = end.replace(hour=23, minute=59, second=59)

    print_sales = (
        db.session.scalar(
            select(func.coalesce(func.sum(PrintOrder.total_amount), 0)).where(
                PrintOrder.order_status != "cancelled",
                PrintOrder.created_at >= start,
                PrintOrder.created_at <= end,
            )
        )
        or 0
    )
    stationery_sales = (
        db.session.scalar(
            select(func.coalesce(func.sum(ShopOrder.total_amount), 0)).where(
                ShopOrder.order_status != "cancelled",
                ShopOrder.created_at >= start,
                ShopOrder.created_at <= end,
            )
        )
        or 0
    )
    paid_at = func.coalesce(Payment.paid_at, Payment.created_at)
    paid_revenue = (
        db.session.scalar(
            select(
                func.coalesce(func.sum(Payment.amount - Payment.refunded_amount), 0)
            ).where(
                Payment.payment_status.in_(("paid", "partially_refunded")),
                paid_at >= start,
                paid_at <= end,
            )
        )
        or 0
    )
    refunds = (
        db.session.scalar(
            select(func.coalesce(func.sum(Payment.refunded_amount), 0)).where(
                Payment.refunded_amount > 0,
                Payment.refunded_at.is_not(None),
                Payment.refunded_at >= start,
                Payment.refunded_at <= end,
            )
        )
        or 0
    )
    purchase_total = (
        db.session.scalar(
            select(func.coalesce(func.sum(Purchase.total_cost), 0)).where(
                Purchase.purchase_date >= start,
                Purchase.purchase_date <= end,
            )
        )
        or 0
    )
    expense_total = (
        db.session.scalar(
            select(func.coalesce(func.sum(Expense.amount), 0)).where(
                Expense.expense_date >= start,
                Expense.expense_date <= end,
            )
        )
        or 0
    )
    report = {
        "gross_sales": Decimal(str(print_sales)) + Decimal(str(stationery_sales)),
        "print_sales": Decimal(str(print_sales)),
        "stationery_sales": Decimal(str(stationery_sales)),
        "paid_revenue": Decimal(str(paid_revenue)),
        "refunds": Decimal(str(refunds)),
        "purchases": Decimal(str(purchase_total)),
        "expenses": Decimal(str(expense_total)),
        "estimated_surplus": Decimal(str(paid_revenue))
        - Decimal(str(refunds))
        - Decimal(str(purchase_total))
        - Decimal(str(expense_total)),
        "print_orders": db.session.scalar(
            select(func.count())
            .select_from(PrintOrder)
            .where(PrintOrder.created_at >= start, PrintOrder.created_at <= end)
        )
        or 0,
        "stationery_orders": db.session.scalar(
            select(func.count())
            .select_from(ShopOrder)
            .where(ShopOrder.created_at >= start, ShopOrder.created_at <= end)
        )
        or 0,
        "pending_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(
                Payment.payment_status == "pending",
                Payment.created_at >= start,
                Payment.created_at <= end,
            )
        )
        or 0,
        "paid_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(
                Payment.payment_status == "paid",
                Payment.created_at >= start,
                Payment.created_at <= end,
            )
        )
        or 0,
        "refunded_payments": db.session.scalar(
            select(func.count())
            .select_from(Payment)
            .where(
                Payment.payment_status.in_(("refunded", "partially_refunded")),
                Payment.created_at >= start,
                Payment.created_at <= end,
            )
        )
        or 0,
    }

    format_name = request.args.get("format")
    if format_name == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "SRI Printers report",
                start.strftime("%Y-%m-%d"),
                end.strftime("%Y-%m-%d"),
            ]
        )
        writer.writerow(["Metric", "Value"])
        for key, value in report.items():
            writer.writerow([key.replace("_", " ").title(), value])
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition": (
                    f"attachment; filename=sri-printers-report-{start.strftime('%Y%m%d')}-{end.strftime('%Y%m%d')}.csv"
                )
            },
        )
    return render_template(
        "admin/management.html",
        section="reports",
        records=report,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        active_page="reports",
    )


@management_bp.route("/settings", methods=["GET", "POST"])
@admin_required
def settings():
    if request.method == "POST":
        try:
            numeric_keys = (
                "price_bw_per_page",
                "price_color_per_page",
                "delivery_base_price",
                "delivery_price_per_km",
            )
            for key in numeric_keys:
                value = parse_decimal(request.form.get(key, ""), key)
                if value < 0:
                    raise ValueError(f"{key} cannot be negative.")

            text_keys = ("shop_name", "shop_phone", "shop_address")
            values = {key: request.form.get(key, "").strip() for key in text_keys}
            for key in text_keys:
                if not values[key]:
                    continue
                setting = db.session.get(WebsiteSetting, key)
                if setting is None:
                    setting = WebsiteSetting(key=key, value=values[key])
                    db.session.add(setting)
                else:
                    setting.value = values[key]
                setting.updated_by = getattr(current_user, "id", None)

            for key in numeric_keys:
                value = parse_decimal(request.form.get(key, ""), key)
                setting = db.session.get(WebsiteSetting, key)
                if setting is None:
                    setting = WebsiteSetting(key=key, value=str(value))
                    db.session.add(setting)
                else:
                    setting.value = str(value)
                setting.updated_by = getattr(current_user, "id", None)

            maintenance = (
                "true" if request.form.get("maintenance_mode") == "on" else "false"
            )
            maintenance_setting = db.session.get(WebsiteSetting, "maintenance_mode")
            if maintenance_setting is None:
                maintenance_setting = WebsiteSetting(
                    key="maintenance_mode", value=maintenance
                )
                db.session.add(maintenance_setting)
            else:
                maintenance_setting.value = maintenance
            maintenance_setting.updated_by = getattr(current_user, "id", None)

            maintenance_message = request.form.get("maintenance_message", "").strip()
            if maintenance_message:
                message_setting = db.session.get(WebsiteSetting, "maintenance_message")
                if message_setting is None:
                    message_setting = WebsiteSetting(
                        key="maintenance_message", value=maintenance_message
                    )
                    db.session.add(message_setting)
                else:
                    message_setting.value = maintenance_message
                message_setting.updated_by = getattr(current_user, "id", None)

            audit_action(
                "settings_updated",
                "settings",
                None,
                "Website settings",
                getattr(current_user, "id", None),
            )
            db.session.commit()
            flash("Settings saved.", "success")
        except (ValueError, InvalidOperation) as exc:
            db.session.rollback()
            flash(str(exc), "error")
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Admin settings save failed")
            flash("Unable to save settings.", "error")
    keys = db.session.scalars(select(WebsiteSetting)).all()
    settings_data = {item.key: item.value for item in keys}
    return render_template(
        "admin/management.html",
        section="settings",
        records=settings_data,
        active_page="settings",
    )
