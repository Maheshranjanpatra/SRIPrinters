from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService

services_bp = Blueprint("services", __name__, url_prefix="/services")

@services_bp.get("/")
def services_page():
    services = db.session.scalars(
        select(BusinessService)
        .where(BusinessService.is_active.is_(True))
        .order_by(BusinessService.display_order.asc(), BusinessService.name.asc())
    ).all()
    return render_template("pages/services.html", managed_services=services)
