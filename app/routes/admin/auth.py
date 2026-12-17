import hmac
import secrets
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import select, delete, func
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.admin import Admin
from app.models.business import AdminLoginAttempt

auth_bp = Blueprint("auth", __name__, url_prefix="/admin")

def _login_rate_status(ip_address):
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(
        seconds=int(current_app.config["ADMIN_LOGIN_WINDOW_SECONDS"])
    )
    attempt_count = db.session.scalar(
        select(func.count()).select_from(AdminLoginAttempt).where(
            AdminLoginAttempt.ip_address == ip_address,
            AdminLoginAttempt.attempted_at >= window_start,
        )
    ) or 0
    if attempt_count < int(current_app.config["ADMIN_LOGIN_MAX_ATTEMPTS"]):
        return False

    latest = db.session.scalar(
        select(AdminLoginAttempt.attempted_at)
        .where(AdminLoginAttempt.ip_address == ip_address)
        .order_by(AdminLoginAttempt.attempted_at.desc())
        .limit(1)
    )
    if latest is None:
        return False
    if latest.tzinfo is None:
        latest = latest.replace(tzinfo=timezone.utc)
    return now - latest < timedelta(
        seconds=int(current_app.config["ADMIN_LOGIN_BLOCK_SECONDS"])
    )


def _record_failed_login(ip_address):
    db.session.add(AdminLoginAttempt(ip_address=ip_address))
    db.session.commit()


def _clear_failed_logins(ip_address):
    db.session.execute(
        delete(AdminLoginAttempt).where(
            AdminLoginAttempt.ip_address == ip_address
        )
    )
    db.session.commit()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    ip_address = request.remote_addr or "unknown"
    if request.method == "POST" and _login_rate_status(ip_address):
        flash("Too many login attempts. Please wait before trying again.", "error")
        return render_template("admin/login.html"), 429

    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        username = str(current_app.config.get("ADMIN_USERNAME") or "").strip()
        password_hash = str(current_app.config.get("ADMIN_PASSWORD_HASH") or "").strip()
        password_plain = str(current_app.config.get("ADMIN_PASSWORD") or "")

        username_valid = bool(username) and hmac.compare_digest(email, username)
        password_valid = False
        if username_valid:
            try:
                if password_hash:
                    password_valid = check_password_hash(password_hash, password)
                elif password_plain:
                    password_valid = hmac.compare_digest(password, password_plain)
            except ValueError:
                current_app.logger.error(
                    "ADMIN_PASSWORD_HASH is not a valid password hash."
                )
                password_valid = False

        admin = db.session.scalar(select(Admin).where(Admin.email == username)) if username else None
        if username_valid and password_valid:
            if admin is None:
                admin = Admin(
                    name="Administrator",
                    email=username,
                    role="super_admin",
                    is_active=True,
                )
                admin.password_hash = generate_password_hash(password_plain or secrets.token_urlsafe(32))
                db.session.add(admin)
                db.session.commit()

            if not admin.is_active:
                _record_failed_login(ip_address)
                flash("Invalid username or password.", "error")
                return render_template("admin/login.html"), 401

            session.clear()
            login_user(admin, remember=remember, fresh=True)
            session.permanent = True
            session["admin_last_activity"] = time.time()
            _clear_failed_logins(ip_address)
            admin.last_login = datetime.now(timezone.utc)
            db.session.commit()

            flash("Login successful.", "success")

            next_url = request.args.get("next", "")
            parsed_url = urlparse(next_url)

            if not parsed_url.netloc and next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)

            return redirect(url_for("admin_dashboard.dashboard"))

        _record_failed_login(ip_address)
        flash("Invalid username or password.", "error")
        return render_template("admin/login.html"), 401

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
