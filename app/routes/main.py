from flask import Blueprint, render_template, url_for

from app.services.catalog import get_active_business_services

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    services = get_active_business_services()
    homepage_services = [
        {
            "title": service.name,
            "description": service.description or "",
            "actionLabel": "View service",
            "href": url_for(
                "services.services_page",
                _anchor=f"service-{service.slug}",
            ),
            "icon": "grid",
        }
        for service in services
    ]
    return render_template(
        "pages/index.html",
        homepage_services=homepage_services,
    )
