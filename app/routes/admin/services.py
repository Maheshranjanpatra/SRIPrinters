import re

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService
from app.models.service_order import ServiceOrder
from app.services.admin import audit_action

from . import admin_required

admin_services_bp = Blueprint(
    "admin_services",
    __name__,
    url_prefix="/admin/services",
)


def slugify(value):
    value = re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-")
    return value or "service"


def render_services_page(service=None):
    services = db.session.scalars(
        select(BusinessService).order_by(
            BusinessService.display_order.asc(),
            BusinessService.name.asc(),
        )
    ).all()
    return render_template(
        "admin/services.html",
        services=services,
        service=service,
        active_page="services",
    )


@admin_services_bp.get("/", strict_slashes=False)
@admin_required
def list_services():
    return render_services_page()


@admin_services_bp.get("/<int:service_id>/edit")
@admin_required
def edit_service(service_id):
    service = db.session.get(BusinessService, service_id)
    if service is None:
        flash("Service not found.", "error")
        return redirect(url_for("admin_services.list_services"))
    return render_services_page(service)


@admin_services_bp.post("/save")
@admin_required
def save_service():
    try:
        raw_service_id = request.form.get("service_id", "").strip()
        service_id = int(raw_service_id) if raw_service_id else None
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price_label = request.form.get("price_label", "").strip()
        required_documents = request.form.get("required_documents", "").strip()
        display_order = int(request.form.get("display_order", "0"))

        if not name or len(name) > 200:
            raise ValueError("Enter a service name up to 200 characters.")
        if len(price_label) > 120:
            raise ValueError("The price label cannot exceed 120 characters.")
        if len(description) > 10000 or len(required_documents) > 10000:
            raise ValueError(
                "Description and required documents cannot exceed 10,000 characters."
            )
        if display_order < 0:
            raise ValueError("Display order cannot be negative.")

        service = db.session.get(BusinessService, service_id) if service_id else None
        if service_id and service is None:
            raise ValueError("The service you are editing no longer exists.")

        base_slug = slugify(name)
        slug = base_slug
        suffix = 2

        while True:
            statement = select(BusinessService.id).where(BusinessService.slug == slug)
            if service is not None:
                statement = statement.where(BusinessService.id != service.id)
            if db.session.scalar(statement) is None:
                break
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        is_new = service is None
        if is_new:
            service = BusinessService(name=name, slug=slug)
            db.session.add(service)

        service.name = name
        service.slug = slug
        service.description = description or None
        service.price_label = price_label or None
        service.required_documents = required_documents or None
        service.display_order = display_order
        service.is_active = request.form.get("is_active") == "on"

        db.session.flush()
        audit_action(
            "created" if is_new else "updated",
            "business_service",
            service.id,
            f"Service: {service.name}",
            getattr(current_user, "id", None),
        )
        db.session.commit()
        flash(
            "Service created successfully."
            if is_new
            else "Service updated successfully.",
            "success",
        )

    except (ValueError, TypeError) as exc:
        db.session.rollback()
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin service save failed")
        flash("Unable to save the service.", "error")

    return redirect(url_for("admin_services.list_services"))


@admin_services_bp.post("/<int:service_id>/toggle")
@admin_required
def toggle_service(service_id):
    service = db.session.get(BusinessService, service_id)
    if service is None:
        flash("Service not found.", "error")
        return redirect(url_for("admin_services.list_services"))

    service.is_active = not service.is_active
    action = "activated" if service.is_active else "paused"

    audit_action(
        action,
        "business_service",
        service.id,
        f"Service: {service.name}",
        getattr(current_user, "id", None),
    )
    db.session.commit()
    flash(
        "Service is now active." if service.is_active else "Service has been paused.",
        "success",
    )
    return redirect(url_for("admin_services.list_services"))


@admin_services_bp.post("/<int:service_id>/delete")
@admin_required
def delete_service(service_id):
    service = db.session.get(BusinessService, service_id)
    if service is None:
        flash("Service not found.", "error")
        return redirect(url_for("admin_services.list_services"))

    try:
        service_name = service.name
        service_orders = db.session.scalars(
            select(ServiceOrder).where(ServiceOrder.service_id == service.id)
        ).all()

        for order in service_orders:
            order.service_id = None

        audit_action(
            "deleted",
            "business_service",
            service.id,
            f"Service: {service_name}",
            getattr(current_user, "id", None),
        )
        db.session.delete(service)
        db.session.commit()
        flash(
            "Service deleted. Existing service orders have been preserved.", "success"
        )
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin service deletion failed")
        flash("Unable to delete the service.", "error")

    return redirect(url_for("admin_services.list_services"))
