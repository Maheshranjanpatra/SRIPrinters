from flask import Blueprint, redirect, url_for

from . import admin_required

dashboard_bp = Blueprint("admin_dashboard", __name__, url_prefix="/admin")


@dashboard_bp.get("/")
@admin_required
def dashboard():
    return redirect(url_for("admin_products.list_products"))
