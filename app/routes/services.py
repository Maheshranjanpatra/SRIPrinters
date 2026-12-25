from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService
from app.services.order import create_service_order
from app.services.notification import notify_order_created

services_bp = Blueprint("services", __name__, url_prefix="/services")

@services_bp.get("/")
def services_page():
    services = db.session.scalars(
        select(BusinessService)
        .where(BusinessService.is_active.is_(True))
        .order_by(BusinessService.display_order.asc(), BusinessService.name.asc())
    ).all()
    return render_template("pages/services.html", managed_services=services)


@services_bp.post("/request")
def create_service_request():
    try:
        service_id = int(request.form.get("service_id", ""))
        order = create_service_order(
            service_id=service_id,
            customer_name=request.form.get("customer_name", ""),
            customer_phone=request.form.get("customer_phone", ""),
            customer_email=request.form.get("customer_email", ""),
            request_details=request.form.get("request_details", ""),
        )
        flash(f"Service request submitted. Order ID: {order.order_number}", "success")
    except (TypeError, ValueError):
        db.session.rollback()
        flash("Please complete the service request form.", "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Unexpected service request failure")
        flash("Unable to submit the service request.", "error")
    else:
        try:
            notify_order_created(order, "service")
        except Exception:
            current_app.logger.exception("Service request notification failed")
    return redirect(url_for("services.services_page"))
