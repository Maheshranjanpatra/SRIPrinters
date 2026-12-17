from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.inventory import Inventory, InventoryMovement
from app.services.inventory import adjust_stock
from app.services.admin import audit_action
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
    movements = db.session.scalars(
        select(InventoryMovement)
        .order_by(InventoryMovement.created_at.desc())
        .limit(100)
    ).all()

    return render_template(
        "admin/inventory.html",
        records=records,
        movements=movements,
        active_page="inventory",
    )


@inventory_bp.post("/<int:product_id>/adjust")
@admin_required
def adjust_inventory(product_id):
    try:
        quantity_change = int(request.form.get("quantity_change", "0"))
        movement_type = request.form.get("movement_type", "adjustment")
        note = request.form.get("note", "").strip() or None
        adjust_stock(
            product_id,
            quantity_change,
            movement_type=movement_type,
            note=note,
        )
        audit_action(
            "inventory_adjusted",
            "product",
            product_id,
            f"{quantity_change:+d} units",
            getattr(current_user, "id", None),
        )
        db.session.commit()
        flash("Inventory updated.", "success")
    except (ValueError, Exception) as exc:
        db.session.rollback()
        flash(str(exc) if isinstance(exc, ValueError) else "Unable to update inventory.", "error")
    return redirect(url_for("admin_inventory.list_inventory"))
