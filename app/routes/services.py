from flask import (
    Blueprint,
    render_template,
)
from app.services.catalog import (
    SERVICE_PRESENTATION,
    get_active_business_services,
)

services_bp = Blueprint("services", __name__, url_prefix="/services")


@services_bp.get("/")
def services_page():
    services = get_active_business_services()

    return render_template(
        "pages/services.html",
        managed_services=services,
        service_presentation=SERVICE_PRESENTATION,
    )
