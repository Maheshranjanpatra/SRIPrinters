from decimal import Decimal, InvalidOperation

from flask import current_app
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.business import WebsiteSetting


def get_website_setting(key, default=None):
    try:
        setting = db.session.get(WebsiteSetting, key)
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Unable to read website setting %s.", key)
        return default

    if setting is None:
        return default

    return setting.value


def get_numeric_setting(key, default, minimum=0):
    raw_value = get_website_setting(key, default)

    if raw_value is None or str(raw_value).strip() == "":
        raw_value = default

    try:
        value = Decimal(str(raw_value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise RuntimeError(f"Website setting {key} is invalid.") from exc

    if not value.is_finite() or value < Decimal(str(minimum)):
        raise RuntimeError(f"Website setting {key} is invalid.")

    return value
