from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.inquiry import Inquiry
from . import admin_required
from app.services.admin import audit_action
from datetime import datetime, timezone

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
        inquiries=inquiries,
        active_page="inquiries"
    )


@inquiries_bp.post("/<int:inquiry_id>/update")
@admin_required
def update_inquiry(inquiry_id):
    inquiry = db.session.get(Inquiry, inquiry_id)
    if inquiry is None:
        flash("Enquiry not found.", "error")
        return redirect(url_for("admin_inquiries.list_inquiries"))
    status = request.form.get("status", "").strip().lower()
    if status not in {"new", "in_progress", "resolved", "closed"}:
        flash("Invalid enquiry status.", "error")
    else:
        inquiry.status = status
        inquiry.admin_note = request.form.get("admin_note", "").strip() or inquiry.admin_note
        inquiry.assigned_admin_id = getattr(current_user, "id", None)
        inquiry.resolved_at = datetime.now(timezone.utc) if status == "resolved" else None
        audit_action("inquiry_updated", "inquiry", inquiry.inquiry_number, status, getattr(current_user, "id", None))
        db.session.commit()
        flash("Enquiry updated.", "success")
    return redirect(url_for("admin_inquiries.list_inquiries"))
