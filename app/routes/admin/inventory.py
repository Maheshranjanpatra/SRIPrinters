from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.inventory import Inventory
from . import admin_required

inventory_bp = Blueprint(
    "admin_inventory",
    __name__,
    url_prefix="/admin/inventory"
)

@inventory_bp.get("/")
@admin_required
def list_inventory():
    records = db.session.scalars(
        select(Inventory).order_by(Inventory.updated_at.desc())
    ).all()

    return render_template(
        "admin/inventory.html",
        records=records
    )
