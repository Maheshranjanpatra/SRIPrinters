from urllib.parse import urlparse

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import select

from app.extensions import db
from app.models.admin import Admin

auth_bp = Blueprint("auth", __name__, url_prefix="/admin")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        admin = db.session.scalar(
            select(Admin).where(Admin.email == email)
        )

        if admin and admin.is_active and admin.check_password(password):
            session.clear()

            login_user(
                admin,
                remember=remember,
                fresh=True
            )

            session.permanent = True
            flash("Login successful.", "success")

            next_url = request.args.get("next", "")
            parsed_url = urlparse(next_url)

            if not parsed_url.netloc and next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)

            return redirect(url_for("admin_dashboard.dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("admin/login.html")

@auth_bp.post("/logout")
@login_required
def logout():
    if not getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    logout_user()
    session.clear()

    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
