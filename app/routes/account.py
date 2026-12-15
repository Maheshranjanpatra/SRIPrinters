import re

from authlib.integrations.base_client.errors import OAuthError
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)
from flask_login import current_user, login_user, logout_user, login_required
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db, oauth
from app.models.customer import Customer


account_bp = Blueprint("account", __name__, url_prefix="/account")


def get_google_client():
    if (
        not current_app.config.get("GOOGLE_CLIENT_ID")
        or not current_app.config.get("GOOGLE_CLIENT_SECRET")
    ):
        return None

    return oauth.create_client("google")


def normalize_indian_mobile(phone):
    """
    Accepts:
    9876543210
    919876543210
    +919876543210
    +91 98765 43210
    98765-43210

    Returns normalized +91XXXXXXXXXX or None.
    """

    phone = (phone or "").strip()

    if not phone or len(phone) > 20:
        return None

    # Only allow phone-number formatting characters.
    if not re.fullmatch(r"\+?[\d\s()-]+", phone):
        return None

    # A plus sign is only allowed at the beginning.
    if "+" in phone[1:]:
        return None

    digits = re.sub(r"\D", "", phone)

    # Remove Indian country code when present.
    if phone.startswith("+91"):
        if len(digits) != 12:
            return None
        digits = digits[2:]

    elif len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]

    if not re.fullmatch(r"[6-9]\d{9}", digits):
        return None

    return f"+91{digits}"


def has_complete_profile(customer):
    """Check both the completion flag and required profile fields."""

    if not customer.profile_completed:
        return False

    if not (customer.name or "").strip():
        return False

    if not (customer.delivery_address or "").strip():
        return False

    if not normalize_indian_mobile(customer.phone):
        return False

    return True


@account_bp.get("/login")
def login():
    if current_user.is_authenticated:
        if getattr(current_user, "is_admin", False):
            return redirect(url_for("main.home"))

        if not has_complete_profile(current_user):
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

    except Exception:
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

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to save customer after Google authentication"
        )
        flash("Unable to complete sign-in. Please try again.", "error")
        return redirect(url_for("account.login"))

    if not customer.is_active:
        flash("This account is currently unavailable.", "error")
        return redirect(url_for("account.login"))

    session.clear()

    login_user(
        customer,
        remember=False,
        fresh=True
    )

    session.permanent = True

    if not has_complete_profile(customer):
        return redirect(url_for("account.complete_profile"))

    return redirect(url_for("main.home"))


@account_bp.route("/complete-profile", methods=["GET", "POST"])
@login_required
def complete_profile():
    if getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    if has_complete_profile(current_user):
        return redirect(url_for("account.profile"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("delivery_address", "").strip()

        normalized_phone = normalize_indian_mobile(phone)

        if not name:
            flash("Please enter your full name.", "error")

        elif len(name) > 150:
            flash("Your name cannot exceed 150 characters.", "error")

        elif not normalized_phone:
            flash("Enter a valid 10-digit Indian mobile number.", "error")

        elif not address:
            flash("Please enter your delivery address.", "error")

        elif len(address) > 1000:
            flash("Your delivery address cannot exceed 1000 characters.", "error")

        else:
            current_user.name = name
            current_user.phone = normalized_phone
            current_user.delivery_address = address
            current_user.profile_completed = True

            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                current_app.logger.exception(
                    "Failed to save customer profile"
                )
                flash(
                    "We couldn't save your profile. Please try again.",
                    "error"
                )
            else:
                flash("Your profile has been saved.", "success")
                return redirect(url_for("main.home"))

    return render_template("account/complete_profile.html")


@account_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if getattr(current_user, "is_admin", False):
        return redirect(url_for("main.home"))

    if not has_complete_profile(current_user):
        return redirect(url_for("account.complete_profile"))

    form_data = {
        "name": current_user.name or "",
        "phone": (
            current_user.phone[3:]
            if current_user.phone and current_user.phone.startswith("+91")
            else current_user.phone or ""
        ),
        "delivery_address": current_user.delivery_address or ""
    }

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "delivery_address": request.form.get("delivery_address", "").strip()
        }

        name = form_data["name"]
        normalized_phone = normalize_indian_mobile(form_data["phone"])
        address = form_data["delivery_address"]

        if not name:
            flash("Name cannot be empty.", "error")

        elif len(name) > 150:
            flash("Your name cannot exceed 150 characters.", "error")

        elif not normalized_phone:
            flash("Enter a valid 10-digit Indian mobile number.", "error")

        elif not address:
            flash("Delivery address cannot be empty.", "error")

        elif len(address) > 1000:
            flash("Your delivery address cannot exceed 1000 characters.", "error")

        else:
            current_user.name = name
            current_user.phone = normalized_phone
            current_user.delivery_address = address

            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                current_app.logger.exception(
                    "Failed to update customer profile"
                )
                flash(
                    "Unable to update your profile. Please try again.",
                    "error"
                )
            else:
                flash("Profile updated successfully.", "success")
                return redirect(url_for("account.profile"))

    return render_template(
        "account/profile.html",
        form_data=form_data
    )


@account_bp.post("/logout")
@login_required
def logout():
    logout_user()

    # Do not keep the authenticated session's permanent lifetime.
    session.permanent = False

    flash("You have been signed out.", "success")
    return redirect(url_for("main.home"))
