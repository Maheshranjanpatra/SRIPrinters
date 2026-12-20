from flask import Blueprint, render_template
from flask_login import current_user

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")


@contact_bp.get("/")
def contact_page():
    contact_customer_name = ""

    if current_user.is_authenticated and not getattr(current_user, "is_admin", False):
        contact_customer_name = (current_user.name or current_user.email or "").strip()

    return render_template(
        "pages/contact.html",
        contact_customer_name=contact_customer_name,
    )
