
import hmac
import secrets
from urllib.parse import urljoin, urlsplit

from flask import request
from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)


def hash_password(password):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    return generate_password_hash(password)


def verify_password(password_hash, password):
    if not password_hash or not isinstance(password, str):
        return False

    return check_password_hash(password_hash, password)


def generate_secure_token(length=32):
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValueError("Token length must be an integer.")

    if length < 16 or length > 128:
        raise ValueError("Token length must be between 16 and 128.")

    return secrets.token_urlsafe(length)


def generate_numeric_otp(length=6):
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValueError("OTP length must be an integer.")

    if length < 4 or length > 10:
        raise ValueError("OTP length must be between 4 and 10.")

    return "".join(
        secrets.choice("0123456789")
        for _ in range(length)
    )


def secure_compare(value_a, value_b):
    if not isinstance(value_a, str) or not isinstance(value_b, str):
        return False

    return hmac.compare_digest(value_a, value_b)


def is_safe_redirect(target):
    if not target:
        return False

    reference_url = urlsplit(request.host_url)
    target_url = urlsplit(urljoin(request.host_url, target))

    return (
        target_url.scheme in {"http", "https"}
        and target_url.netloc == reference_url.netloc
    )


def get_safe_redirect(target, fallback="/"):
    if is_safe_redirect(target):
        return target

    return fallback
