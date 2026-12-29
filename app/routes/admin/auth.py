import hmac
import time
from datetime import datetime, timedelta, timezone

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import delete, func, select
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models.admin import Admin
from app.models.business import AdminLoginAttempt

auth_bp = Blueprint("auth", __name__, url_prefix="/admin")


def _is_active_admin():
    return (
        current_user.is_authenticated
        and getattr(current_user, "is_admin", False)
        and getattr(current_user, "is_active", False)
    )


def _login_rate_status(ip_address):
    now = datetime.now(timezone.utc)
    retention_start = now - timedelta(
        seconds=int(current_app.config["ADMIN_LOGIN_ATTEMPT_RETENTION_SECONDS"])
    )
    db.session.execute(
        delete(AdminLoginAttempt).where(
            AdminLoginAttempt.attempted_at < retention_start
        )
    )
    db.session.commit()

    window_start = now - timedelta(
        seconds=int(current_app.config["ADMIN_LOGIN_WINDOW_SECONDS"])
    )
    attempt_count = (
        db.session.scalar(
            select(func.count())
            .select_from(AdminLoginAttempt)
            .where(
                AdminLoginAttempt.ip_address == ip_address,
                AdminLoginAttempt.attempted_at >= window_start,
            )
        )
        or 0
    )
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


def _record_login_attempt(ip_address):
    db.session.add(AdminLoginAttempt(ip_address=ip_address))
    db.session.commit()


def _clear_failed_logins(ip_address):
    db.session.execute(
        delete(AdminLoginAttempt).where(AdminLoginAttempt.ip_address == ip_address)
    )
    db.session.commit()


def _failed_login(ip_address):
    _record_login_attempt(ip_address)
    if _login_rate_status(ip_address):
        return jsonify({
            "ok": False,
            "error": "Too many login attempts.",
            "retry_after": int(current_app.config["ADMIN_LOGIN_BLOCK_SECONDS"]),
        }), 429
    return jsonify({"ok": False, "error": "Invalid username or password."}), 401


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if _is_active_admin():
            return redirect(url_for("admin_dashboard.dashboard"))
        return render_template("admin/login.html")

    if _is_active_admin():
        return jsonify({"ok": True, "redirect_url": url_for("admin_dashboard.dashboard")}), 200

    ip_address = request.remote_addr or "unknown"
    if _login_rate_status(ip_address):
        return jsonify({
            "ok": False,
            "error": "Too many login attempts.",
            "retry_after": int(current_app.config["ADMIN_LOGIN_BLOCK_SECONDS"]),
        }), 429

    data = request.get_json(silent=True) or request.form
    username = str(data.get("username") or data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    configured_username = str(current_app.config.get("ADMIN_USERNAME") or "").strip().lower()
    password_hash = str(current_app.config.get("ADMIN_PASSWORD_HASH") or "").strip()

    if not username or not password:
        return jsonify({"ok": False, "error": "Enter your username and password."}), 400

    username_valid = bool(configured_username) and hmac.compare_digest(
        username, configured_username
    )
    password_valid = False
    if username_valid and password_hash:
        try:
            password_valid = check_password_hash(password_hash, password)
        except ValueError:
            current_app.logger.error("ADMIN_PASSWORD_HASH is not a valid password hash.")

    admin = None
    if username_valid:
        admin = db.session.scalar(
            select(Admin).where(func.lower(Admin.email) == configured_username)
        )

    if not username_valid or not password_valid:
        return _failed_login(ip_address)

    if admin is None:
        admin = Admin(
            name=current_app.config.get("ADMIN_DISPLAY_NAME", "Administrator"),
            email=configured_username,
            role="super_admin",
            password_hash=password_hash,
            is_active=True,
        )
        db.session.add(admin)
        db.session.flush()
    elif not admin.is_active:
        return _failed_login(ip_address)

    session.clear()
    login_user(admin, fresh=True)
    session.permanent = True
    session["admin_last_activity"] = time.time()
    _clear_failed_logins(ip_address)

    admin.last_login = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({
        "ok": True,
        "redirect_url": url_for("admin_dashboard.dashboard"),
    }), 200


@auth_bp.get("/session-status")
def session_status():
    authenticated = _is_active_admin()
    return jsonify({"authenticated": bool(authenticated)})


@auth_bp.post("/logout")
@login_required
def logout():
    session.clear()
    logout_user()
    session["admin_logged_out"] = True
    flash("You have been logged out.", "success")
    return redirect(url_for("main.home"))
