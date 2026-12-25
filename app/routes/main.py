from urllib.parse import urlparse

from flask import Blueprint, render_template, url_for
from sqlalchemy import select

from app.extensions import db
from app.models.announcement import Announcement
from app.services.catalog import get_active_business_services

main_bp = Blueprint("main", __name__)


def _safe_announcement_url(value):
    value = str(value or "").strip()
    if value.startswith("/") and not value.startswith("//"):
        return value

    parsed = urlparse(value)
    if parsed.scheme == "https" and parsed.netloc:
        return value

    return None


@main_bp.route("/")
def home():
    records = db.session.scalars(
        select(Announcement)
        .where(Announcement.is_active.is_(True))
        .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
    ).all()
    announcements = [item for item in records if item.is_currently_visible]
    announcement_links = {
        item.id: _safe_announcement_url(item.link_url) for item in announcements
    }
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
        announcements=announcements,
        announcement_links=announcement_links,
        homepage_services=homepage_services,
    )
