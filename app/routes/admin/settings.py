from flask import Blueprint, render_template, current_app

from . import admin_required

settings_bp = Blueprint(
    "admin_settings",
    __name__,
    url_prefix="/admin/settings"
)

@settings_bp.get("/")
@admin_required
def settings():
    settings_data = {
        "shop_name": current_app.config.get("SHOP_NAME"),
        "shop_whatsapp_number": current_app.config.get("SHOP_WHATSAPP_NUMBER"),
        "max_content_length": current_app.config.get("MAX_CONTENT_LENGTH"),
        "price_bw_per_page": current_app.config.get("PRICE_BW_PER_PAGE"),
        "price_color_per_page": current_app.config.get("PRICE_COLOR_PER_PAGE")
    }

    return render_template(
        "admin/settings.html",
        settings=settings_data
    )
