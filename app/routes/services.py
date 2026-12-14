from flask import Blueprint, render_template

services_bp = Blueprint("services", __name__, url_prefix="/services")

@services_bp.get("/")
def services_page():
    return render_template("pages/services.html")
