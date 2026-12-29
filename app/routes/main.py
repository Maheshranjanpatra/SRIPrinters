from flask import Blueprint, render_template, url_for
from sqlalchemy import select

from app.extensions import db
from app.models.business import Banner

from app.services.catalog import get_active_business_services
from app.utils.images import media_url

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    services = get_active_business_services()
    banners = db.session.scalars(
        select(Banner)
        .where(Banner.is_active.is_(True))
        .order_by(Banner.sort_order.asc(), Banner.id.asc())
    ).all()
    homepage_services = [
        {
            "title": service.name,
            "description": service.description or "",
            "actionLabel": "View service",
            "href": url_for(
                "services.services_page",
                _anchor=f"service-{service.slug}",
            ),
            "icon": service.icon,
        }
        for service in services
    ]
    home_banners = [
        {
            "image": media_url(banner.image_url),
            "alt": banner.title or "SRI Printers",
            "title": banner.title or "",
            "description": banner.description or "",
            "href": banner.link_url or "/services/",
        }
        for banner in banners
    ]
    return render_template(
        "pages/index.html",
        homepage_services=homepage_services,
        home_banners=home_banners,
    )
