from flask import Blueprint, current_app, flash, render_template, request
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
        raise ValueError(f"Invalid {name}.")
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"Invalid {name}.")
    return amount.quantize(Decimal("0.01"))


@settings_bp.route("/settings", methods=["GET", "POST"])
@admin_required
def settings():
    if request.method == "POST":
        try:
            text_keys = (
                "shop_name",
                "shop_phone",
                "shop_whatsapp_number",
                "shop_whatsapp_display",
                "shop_email",
                "shop_address",
                "shop_map_url",
                "shop_instagram_handle",
                "shop_instagram_url",
            )
            values = {
                key: request.form.get(key, "").strip()
                for key in text_keys
            }
            for key, value in values.items():
                if not value:
                    continue
                setting = db.session.get(WebsiteSetting, key)
                if setting is None:
                    setting = WebsiteSetting(key=key, value=value)
                    db.session.add(setting)
                else:
                    setting.value = value
                setting.updated_by = getattr(current_user, "id", None)

            numeric_keys = (
                "price_bw_per_page",
                "price_color_per_page",
                "delivery_base_price",
                "delivery_price_per_km",
            )
            for key in numeric_keys:
                raw_value = request.form.get(key)
                if raw_value is None:
                    continue
                value = parse_decimal(raw_value, key)
                setting = db.session.get(WebsiteSetting, key)
                if setting is None:
                    setting = WebsiteSetting(key=key, value=str(value))
                    db.session.add(setting)
                else:
                    setting.value = str(value)
                setting.updated_by = getattr(current_user, "id", None)

            if "maintenance_mode" in request.form or "maintenance_message" in request.form:
                maintenance = (
                    "true"
                    if request.form.get("maintenance_mode") == "on"
                    else "false"
                )
                setting = db.session.get(WebsiteSetting, "maintenance_mode")
                if setting is None:
                    setting = WebsiteSetting(key="maintenance_mode", value=maintenance)
                    db.session.add(setting)
                else:
                    setting.value = maintenance
                setting.updated_by = getattr(current_user, "id", None)

                message = request.form.get("maintenance_message", "").strip()
                if message:
                    setting = db.session.get(
                        WebsiteSetting, "maintenance_message"
                    )
                    if setting is None:
                        setting = WebsiteSetting(
                            key="maintenance_message",
                            value=message,
                        )
                        db.session.add(setting)
                    else:
                        setting.value = message
                    setting.updated_by = getattr(current_user, "id", None)

            audit_action(
                "settings_updated",
                "settings",
                None,
                "Website settings",
                getattr(current_user, "id", None),
            )
            db.session.commit()
            flash("Settings saved.", "success")
        except (ValueError, InvalidOperation) as exc:
            db.session.rollback()
            flash(str(exc), "error")
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Admin settings save failed")
            flash("Unable to save settings.", "error")

    settings_data = {
        item.key: item.value
        for item in db.session.scalars(select(WebsiteSetting)).all()
    }
    return render_template(
        "admin/settings.html",
        records=settings_data,
        active_page="settings",
    )
from decimal import Decimal, InvalidOperation

