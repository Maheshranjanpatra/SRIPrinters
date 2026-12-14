
import secrets
import re

from flask import current_app


def generate_identifier(prefix, random_bytes=6):
    if not isinstance(prefix, str) or not prefix.strip():
        raise ValueError("Identifier prefix is required.")

    if (
        isinstance(random_bytes, bool)
        or not isinstance(random_bytes, int)
        or not 4 <= random_bytes <= 16
    ):
        raise ValueError("Invalid identifier length.")

    prefix = prefix.strip().upper()

    if not re.fullmatch(r"[A-Z0-9_-]{1,20}", prefix):
        raise ValueError("Invalid identifier prefix.")

    random_part = secrets.token_hex(random_bytes).upper()

    return f"{prefix}-{random_part}"


def generate_order_id():
    return generate_identifier(
        current_app.config["ORDER_ID_PREFIX"]
    )


def generate_inquiry_id():
    return generate_identifier(
        current_app.config["INQUIRY_ID_PREFIX"]
    )


def generate_payment_id():
    return generate_identifier(
        current_app.config["PAYMENT_ID_PREFIX"]
    )
