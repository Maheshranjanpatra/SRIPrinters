import re
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.business import WebsiteSetting
from app.services.admin import audit_action

from . import admin_required

settings_bp = Blueprint("admin_settings", __name__, url_prefix="/admin")


def parse_decimal(value, name):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Enter a valid {name}.")

    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{name} cannot be negative or invalid.")

    return amount.quantize(Decimal("0.01"))


def normalize_phone(value, field_name):
    value = str(value or "").strip()

    if not value:
        return ""

    digits = re.sub(r"\D", "", value)

    if digits.startswith("00"):
        digits = digits[2:]

    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    if len(digits) != 10:
        raise ValueError(f"Enter a valid 10-digit Indian number for {field_name}.")

    return digits


def format_indian_phone(value, number_type):
    raw_value = str(value or "").strip()

    if not raw_value:
        return ""

    digits = re.sub(r"\D", "", raw_value)

    if digits.startswith("00"):
        digits = digits[2:]

    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    if len(digits) != 10:
        return raw_value

    if number_type == "phone":
        groups = (
            digits[:5],
            digits[5:],
        )
    else:
        groups = (
            digits[:3],
            digits[3:6],
            digits[6:],
        )

    return "+91 " + "-".join(groups)


def validate_https_url(value, field_name, allowed_hosts=None):
    value = str(value or "").strip()

    if not value:
        return ""

    parsed = urlparse(value)

    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Enter a valid HTTPS URL for {field_name}.")

    if allowed_hosts and parsed.hostname not in allowed_hosts:
        raise ValueError(f"Enter a valid {field_name} URL.")

    return value


def save_setting(key, value):
    value = str(value)

    setting = db.session.get(WebsiteSetting, key)

    if setting is None:
        setting = WebsiteSetting(key=key, value=value)
        db.session.add(setting)
    else:
        setting.value = value

    setting.updated_by = getattr(current_user, "id", None)


def existing_or_default(key, default=""):
    setting = db.session.get(WebsiteSetting, key)

    if setting is not None:
        return setting.value

    return str(default or "")


@settings_bp.route("/settings", methods=["GET", "POST"])
@admin_required
def settings():
    if request.method == "POST":
        try:
            text_keys = {
                "shop_name": "SHOP_NAME",
                "shop_tagline": "SHOP_TAGLINE",
                "shop_phone": "SHOP_PHONE",
                "shop_whatsapp_display": "SHOP_WHATSAPP_DISPLAY",
                "shop_email": "SHOP_EMAIL",
                "shop_instagram_handle": "SHOP_INSTAGRAM_HANDLE",
                "shop_address": "SHOP_ADDRESS",
                "shop_map_url": "SHOP_MAP_URL",
            }

            values = {}

            for key, config_key in text_keys.items():
                if key in request.form:
                    values[key] = request.form.get(key, "").strip()
                else:
                    values[key] = existing_or_default(
                        key,
                        current_app.config.get(config_key, ""),
                    )

            if not values["shop_name"] or len(values["shop_name"]) > 150:
                raise ValueError(
                    "Shop name is required and must be under 150 characters."
                )

            if len(values["shop_tagline"]) > 300:
                raise ValueError("Shop tagline must be under 300 characters.")

            if values["shop_email"]:
                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    values["shop_email"],
                ):
                    raise ValueError("Enter a valid shop email address.")

            phone_digits = normalize_phone(
                values["shop_phone"],
                "phone number",
            )

            same_as_phone = "on" in request.form.getlist("whatsapp_same_as_phone")

            if same_as_phone:
                whatsapp_digits = phone_digits
            else:
                whatsapp_digits = normalize_phone(
                    values["shop_whatsapp_display"],
                    "WhatsApp number",
                )

            values["shop_phone"] = format_indian_phone(
                phone_digits,
                "phone",
            )

            values["shop_whatsapp_display"] = format_indian_phone(
                whatsapp_digits,
                "whatsapp",
            )

            instagram_handle = values["shop_instagram_handle"].strip().lstrip("@")

            if instagram_handle:
                if not re.fullmatch(
                    r"[A-Za-z0-9._]{1,30}",
                    instagram_handle,
                ):
                    raise ValueError("Enter a valid Instagram username.")

                values["shop_instagram_handle"] = "@" + instagram_handle

            instagram_url = (
                f"https://instagram.com/{instagram_handle}/" if instagram_handle else ""
            )

            values["shop_map_url"] = validate_https_url(
                values["shop_map_url"],
                "Google Maps",
            )

            numeric_keys = (
                "price_bw_per_page",
                "price_color_per_page",
            )

            for key in numeric_keys:
                if key in request.form:
                    raw_value = request.form.get(key, "")
                else:
                    raw_value = existing_or_default(
                        key,
                        current_app.config[
                            "PRICE_BW_PER_PAGE"
                            if key == "price_bw_per_page"
                            else "PRICE_COLOR_PER_PAGE"
                        ],
                    )

                values[key] = str(parse_decimal(raw_value, key))

            for key, value in values.items():
                save_setting(key, value)

            save_setting(
                "shop_phone_raw",
                "+91" + phone_digits if phone_digits else "",
            )

            save_setting(
                "shop_whatsapp_number",
                "91" + whatsapp_digits if whatsapp_digits else "",
            )

            save_setting(
                "shop_instagram_url",
                instagram_url,
            )

            save_setting(
                "whatsapp_same_as_phone",
                "true" if same_as_phone else "false",
            )

            # Preserve the existing optional delivery settings.
            for key in (
                "delivery_base_price",
                "delivery_price_per_km",
            ):
                raw_value = request.form.get(key)

                if raw_value is not None:
                    save_setting(
                        key,
                        parse_decimal(raw_value, key),
                    )

            # Preserve the existing maintenance-mode setting behaviour.
            if (
                "maintenance_mode" in request.form
                or "maintenance_message" in request.form
            ):
                maintenance = (
                    "true" if request.form.get("maintenance_mode") == "on" else "false"
                )

                save_setting("maintenance_mode", maintenance)

                message = request.form.get(
                    "maintenance_message",
                    "",
                ).strip()

                if message:
                    save_setting("maintenance_message", message)

            audit_action(
                "settings_updated",
                "settings",
                None,
                "Shop information and printing prices updated",
                getattr(current_user, "id", None),
            )

            db.session.commit()
            flash("Shop settings saved successfully.", "success")

        except (ValueError, InvalidOperation) as exc:
            db.session.rollback()
            flash(str(exc), "error")

        except Exception:
            db.session.rollback()
            current_app.logger.exception("Admin settings save failed")
            flash("Unable to save shop settings.", "error")

    settings_data = {
        "shop_name": current_app.config.get("SHOP_NAME", "SRI Printers"),
        "shop_tagline": current_app.config.get("SHOP_TAGLINE", ""),
        "shop_phone": current_app.config.get("SHOP_PHONE", ""),
        "shop_whatsapp_display": current_app.config.get("SHOP_WHATSAPP_DISPLAY", ""),
        "shop_email": current_app.config.get("SHOP_EMAIL", ""),
        "shop_instagram_handle": current_app.config.get("SHOP_INSTAGRAM_HANDLE", ""),
        "shop_instagram_url": current_app.config.get("SHOP_INSTAGRAM_URL", ""),
        "shop_address": current_app.config.get("SHOP_ADDRESS", ""),
        "shop_map_url": current_app.config.get("SHOP_MAP_URL", ""),
        "price_bw_per_page": str(current_app.config.get("PRICE_BW_PER_PAGE", 3)),
        "price_color_per_page": str(current_app.config.get("PRICE_COLOR_PER_PAGE", 10)),
    }

    stored_settings = {
        item.key: item.value
        for item in db.session.scalars(select(WebsiteSetting)).all()
    }

    settings_data.update(
        {key: value for key, value in stored_settings.items() if key in settings_data}
    )

    settings_data["shop_phone"] = format_indian_phone(
        settings_data.get("shop_phone", ""),
        "phone",
    )

    settings_data["shop_whatsapp_display"] = format_indian_phone(
        settings_data.get("shop_whatsapp_display", ""),
        "whatsapp",
    )

    same_as_phone_setting = stored_settings.get("whatsapp_same_as_phone")

    if same_as_phone_setting is None:
        try:
            same_as_phone = bool(settings_data["shop_phone"]) and normalize_phone(
                settings_data["shop_phone"],
                "phone number",
            ) == normalize_phone(
                settings_data["shop_whatsapp_display"],
                "WhatsApp number",
            )
        except ValueError:
            same_as_phone = False
    else:
        same_as_phone = str(same_as_phone_setting).lower() in {
            "true",
            "1",
            "yes",
            "on",
        }

    if same_as_phone:
        settings_data["shop_whatsapp_display"] = format_indian_phone(
            settings_data["shop_phone"],
            "whatsapp",
        )

    return render_template(
        "admin/settings.html",
        records=settings_data,
        whatsapp_same_as_phone=str(same_as_phone).lower() == "true",
        active_page="settings",
    )
