import hmac
import secrets
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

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
from werkzeug.security import check_password_hash, generate_password_hash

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


def _record_failed_login(ip_address):
    db.session.add(AdminLoginAttempt(ip_address=ip_address))
    db.session.commit()


def _clear_failed_logins(ip_address):
    db.session.execute(
        delete(AdminLoginAttempt).where(AdminLoginAttempt.ip_address == ip_address)
    )
    db.session.commit()


@auth_bp.post("/login/verify-username")
def verify_username():
    if _is_active_admin():
        return jsonify({"ok": False, "error": "You are already signed in."}), 409

    ip_address = request.remote_addr or "unknown"

    if _login_rate_status(ip_address):
        retry_after = int(current_app.config["ADMIN_LOGIN_BLOCK_SECONDS"])
        return jsonify(
            {
                "ok": False,
                "error": "Too many verification attempts. Please wait before trying again.",
                "retry_after": retry_after,
            }
        ), 429

    data = request.get_json(silent=True) or {}
    submitted_username = str(data.get("username") or "").strip().lower()
    configured_username = (
        str(current_app.config.get("ADMIN_USERNAME") or "").strip().lower()
    )

    username_valid = (
        bool(submitted_username)
        and bool(configured_username)
        and hmac.compare_digest(submitted_username, configured_username)
    )

    if username_valid:
        admin = db.session.scalar(
            select(Admin).where(func.lower(Admin.email) == configured_username)
        )

        if admin is not None and not admin.is_active:
            username_valid = False

    if not username_valid:
        session.pop("admin_login_pending_username", None)
        session.pop("admin_login_pending_at", None)
        _record_failed_login(ip_address)

        return jsonify(
            {
                "ok": False,
                "error": "This administrator account could not be verified.",
            }
        ), 401

    session["admin_login_pending_username"] = configured_username
    session["admin_login_pending_at"] = time.time()

    return jsonify(
        {
            "ok": True,
            "account": submitted_username,
        }
    ), 200


@auth_bp.post("/login/authenticate")
def authenticate():
    if _is_active_admin():
        return jsonify(
            {
                "ok": True,
                "redirect_url": url_for("admin_dashboard.dashboard"),
            }
        ), 200

    ip_address = request.remote_addr or "unknown"

    if _login_rate_status(ip_address):
        retry_after = int(current_app.config["ADMIN_LOGIN_BLOCK_SECONDS"])
        return jsonify(
            {
                "ok": False,
                "error": "Too many login attempts. Please wait before trying again.",
                "retry_after": retry_after,
            }
        ), 429

    pending_username = (
        str(session.get("admin_login_pending_username") or "").strip().lower()
    )

    pending_at = session.get("admin_login_pending_at")

    configured_username = (
        str(current_app.config.get("ADMIN_USERNAME") or "").strip().lower()
    )

    verification_timeout = int(current_app.config["ADMIN_LOGIN_VERIFICATION_SECONDS"])

    if (
        not pending_username
        or not configured_username
        or not hmac.compare_digest(pending_username, configured_username)
        or not isinstance(pending_at, (int, float))
        or time.time() - pending_at > verification_timeout
    ):
        session.pop("admin_login_pending_username", None)
        session.pop("admin_login_pending_at", None)

        return jsonify(
            {
                "ok": False,
                "code": "verification_expired",
                "error": "Your username verification has expired. Please verify again.",
            }
        ), 410

    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str) or not password:
        return jsonify(
            {
                "ok": False,
                "error": "Please enter your password.",
            }
        ), 400

    password_hash = str(current_app.config.get("ADMIN_PASSWORD_HASH") or "").strip()

    password_plain = str(current_app.config.get("ADMIN_PASSWORD") or "")

    password_valid = False

    try:
        if password_hash:
            password_valid = check_password_hash(password_hash, password)
        elif password_plain:
            password_valid = hmac.compare_digest(password, password_plain)
    except ValueError:
        current_app.logger.error("ADMIN_PASSWORD_HASH is not a valid password hash.")

    admin = db.session.scalar(
        select(Admin).where(func.lower(Admin.email) == configured_username)
    )

    if not password_valid or (admin is not None and not admin.is_active):
        _record_failed_login(ip_address)

        return jsonify(
            {
                "ok": False,
                "error": "Invalid username or password.",
            }
        ), 401

    if admin is None:
        admin = Admin(
            name=current_app.config.get("ADMIN_DISPLAY_NAME", "Administrator"),
            email=configured_username,
            role="super_admin",
            is_active=True,
        )
        admin.password_hash = generate_password_hash(
            password_plain or secrets.token_urlsafe(32)
        )
        db.session.add(admin)
        db.session.commit()

    remember = bool(data.get("remember"))

    session.clear()
    login_user(admin, remember=remember, fresh=True)

    session.permanent = True
    session["admin_last_activity"] = time.time()

    _clear_failed_logins(ip_address)

    admin.last_login = datetime.now(timezone.utc)
    db.session.commit()

    next_url = request.args.get("next", "")
    parsed_url = urlparse(next_url)

    if (
        not parsed_url.netloc
        and next_url.startswith("/")
        and not next_url.startswith("//")
    ):
        redirect_url = next_url
    else:
        redirect_url = url_for("admin_dashboard.dashboard")

    return jsonify(
        {
            "ok": True,
            "redirect_url": redirect_url,
        }
    ), 200


@auth_bp.post("/login/reset-verification")
def reset_verification():
    session.pop("admin_login_pending_username", None)
    session.pop("admin_login_pending_at", None)

    return jsonify({"ok": True}), 200


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    ip_address = request.remote_addr or "unknown"
    if request.method == "POST" and _login_rate_status(ip_address):
        flash("Too many login attempts. Please wait before trying again.", "error")
        return render_template("admin/login.html"), 429

    if _is_active_admin():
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

        admin = (
            db.session.scalar(select(Admin).where(Admin.email == username))
            if username
            else None
        )
        if username_valid and password_valid:
            if admin is None:
                admin = Admin(
                    name="Administrator",
                    email=username,
                    role="super_admin",
                    is_active=True,
                )
                admin.password_hash = generate_password_hash(
                    password_plain or secrets.token_urlsafe(32)
                )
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

            if (
                not parsed_url.netloc
                and next_url.startswith("/")
                and not next_url.startswith("//")
            ):
                return redirect(next_url)

            return redirect(url_for("admin_dashboard.dashboard"))

        _record_failed_login(ip_address)
        flash("Invalid username or password.", "error")
        return render_template("admin/login.html"), 401

    return render_template("admin/login.html")


@auth_bp.get("/session-status")
def session_status():
    authenticated = (
        current_user.is_authenticated
        and getattr(current_user, "is_admin", False)
        and getattr(current_user, "is_active", False)
    )

    return jsonify({"authenticated": bool(authenticated)})


@auth_bp.post("/logout")
@login_required
def logout():
    if not getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    logout_user()
    session.clear()
    session["admin_logged_out"] = True

    flash("You have been logged out.", "success")
    return redirect(url_for("main.home"), code=303)
