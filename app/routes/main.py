from flask import Blueprint, jsonify, render_template, url_for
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
            "description": (service.description or service.highlights or "").strip(),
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


@main_bp.get("/site.webmanifest")
def webmanifest():
    manifest = {
        "name": "SRI Printers",
        "short_name": "SRI Printers",
        "description": "Printing, stationery and digital services.",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#F4F7FC",
        "theme_color": "#3157D5",
        "icons": [
            {
                "src": media_url(
                    url_for("static", filename="images/android-chrome-192x192.png")
                ),
                "sizes": "192x192",
                "type": "image/png",
            },
            {
                "src": media_url(
                    url_for("static", filename="images/android-chrome-512x512.png")
                ),
                "sizes": "512x512",
                "type": "image/png",
            },
        ],
    }

    response = jsonify(manifest)
    response.mimetype = "application/manifest+json"
    response.headers["Cache-Control"] = "public, max-age=300"
    return response
