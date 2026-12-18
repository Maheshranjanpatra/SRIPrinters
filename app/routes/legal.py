from flask import Blueprint, render_template

legal_bp = Blueprint("legal", __name__)


@legal_bp.get("/privacy/")
def privacy_policy():
    return render_template("pages/privacy.html")


@legal_bp.get("/terms/")
def terms_conditions():
    return render_template("pages/terms.html")
