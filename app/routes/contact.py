from flask import Blueprint, render_template

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")

@contact_bp.get("/")
def contact_page():
    return render_template("pages/contact.html")
