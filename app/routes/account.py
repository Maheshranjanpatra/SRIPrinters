import re

from authlib.integrations.base_client.errors import OAuthError
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for
)
from flask_login import current_user, login_user, logout_user, login_required
from sqlalchemy import select

from app.extensions import db, oauth
from app.models.customer import Customer


account_bp = Blueprint("account", __name__, url_prefix="/account")


def get_google_client():
    if not current_app.config.get("GOOGLE_CLIENT_ID") or not current_app.config.get("GOOGLE_CLIENT_SECRET"):
        return None

    return oauth.create_client("google")


@account_bp.get("/login")
def login():
    if current_user.is_authenticated:
        if getattr(current_user, "is_admin", False):
            return redirect(url_for("main.home"))

        if not current_user.profile_completed:
            return redirect(url_for("account.complete_profile"))

        return redirect(url_for("account.profile"))

    return render_template("account/sign_in.html")


@account_bp.get("/google")
def google_login():
    google = get_google_client()

    if google is None:
        flash("Google sign-in is not configured yet.", "error")
        return redirect(url_for("account.login"))

    redirect_uri = url_for(
        "account.google_callback",
        _external=True
    )

    return google.authorize_redirect(redirect_uri)


@account_bp.get("/google/callback")
def google_callback():
    google = get_google_client()

    if google is None:
        flash("Google sign-in is not configured.", "error")
        return redirect(url_for("account.login"))

    try:
        token = google.authorize_access_token()
        user_info = token.get("userinfo")

        if not user_info:
            response = google.get("userinfo")
            response.raise_for_status()
            user_info = response.json()

    except (OAuthError, Exception):
        current_app.logger.exception("Google OAuth failed")
        flash("Google sign-in failed. Please try again.", "error")
        return redirect(url_for("account.login"))

    google_sub = user_info.get("sub")
    email = (user_info.get("email") or "").strip().lower()
    email_verified = user_info.get("email_verified") is True

    if not google_sub or not email or not email_verified:
        flash("Google did not provide a verified email address.", "error")
        return redirect(url_for("account.login"))

    customer = db.session.scalar(
        select(Customer).where(Customer.google_sub == google_sub)
    )

    if customer is None:
        customer = db.session.scalar(
            select(Customer).where(Customer.email == email)
        )

        if customer is not None:
            if customer.google_sub != google_sub:
                flash(
                    "This email is already associated with another account.",
                    "error"
                )
                return redirect(url_for("account.login"))

        else:
            customer = Customer(
                google_sub=google_sub,
                email=email,
                name=(user_info.get("name") or "").strip() or None
            )
            db.session.add(customer)

    customer.email = email
    db.session.commit()

    if not customer.is_active:
        flash("This account is currently unavailable.", "error")
        return redirect(url_for("account.login"))

    login_user(customer, remember=True, fresh=True)

    if not customer.profile_completed:
        return redirect(url_for("account.complete_profile"))

    return redirect(url_for("main.home"))


@account_bp.route("/complete-profile", methods=["GET", "POST"])
@login_required
def complete_profile():
    if getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    if current_user.profile_completed:
        return redirect(url_for("account.profile"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("delivery_address", "").strip()

        digits = re.sub(r"\D", "", phone)

        if phone.startswith("+91"):
            digits = phone[3:]
            digits = re.sub(r"\D", "", digits)

        elif len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]

        if not name:
            flash("Please enter your name.", "error")

        elif not re.fullmatch(r"[6-9]\d{9}", digits):
            flash("Enter a valid 10-digit Indian mobile number.", "error")

        elif not address:
            flash("Please enter your delivery address.", "error")

        else:
            current_user.name = name
            current_user.phone = f"+91{digits}"
            current_user.delivery_address = address
            current_user.profile_completed = True

            db.session.commit()

            flash("Your profile has been saved.", "success")
            return redirect(url_for("main.home"))

    return render_template("account/complete_profile.html")


@account_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    if not current_user.profile_completed:
        return redirect(url_for("account.complete_profile"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()

        digits = re.sub(r"\D", "", phone)

        if phone.startswith("+91"):
            digits = re.sub(r"\D", "", phone[3:])
        elif len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]

        if not name:
            flash("Name cannot be empty.", "error")

        elif not re.fullmatch(r"[6-9]\d{9}", digits):
            flash("Enter a valid 10-digit Indian mobile number.", "error")

        else:
            current_user.name = name
            current_user.phone = f"+91{digits}"
            db.session.commit()

            flash("Profile updated successfully.", "success")
            return redirect(url_for("account.profile"))

    return render_template("account/profile.html")


@account_bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.home"))
