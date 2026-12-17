from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.announcement import Announcement

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    records = db.session.scalars(
        select(Announcement)
        .where(Announcement.is_active.is_(True))
        .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
    ).all()
    announcements = [
        item for item in records
        if item.is_currently_visible
    ]
    return render_template(
        "pages/index.html",
        announcements=announcements
    )
