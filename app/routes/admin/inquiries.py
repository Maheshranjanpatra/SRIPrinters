from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.inquiry import Inquiry
from . import admin_required

inquiries_bp = Blueprint(
    "admin_inquiries",
    __name__,
    url_prefix="/admin/inquiries"
)

@inquiries_bp.get("/")
@admin_required
def list_inquiries():
    inquiries = db.session.scalars(
        select(Inquiry)
        .order_by(Inquiry.created_at.desc())
        .limit(100)
    ).all()

    return render_template(
        "admin/inquiries.html",
        inquiries=inquiries
    )
