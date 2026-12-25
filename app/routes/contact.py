from flask import Blueprint, render_template, request
from flask_login import current_user

from app.services.catalog import get_active_business_services

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")


@contact_bp.get("/")
def contact_page():
    contact_customer_name = ""

    if current_user.is_authenticated and not getattr(current_user, "is_admin", False):
        contact_customer_name = (current_user.name or current_user.email or "").strip()

    contact_services = get_active_business_services()
    selected_service_slug = request.args.get("service", "").strip()

    if not any(service.slug == selected_service_slug for service in contact_services):
        selected_service_slug = ""

    return render_template(
        "pages/contact.html",
        contact_customer_name=contact_customer_name,
        contact_services=contact_services,
        selected_service_slug=selected_service_slug,
    )
