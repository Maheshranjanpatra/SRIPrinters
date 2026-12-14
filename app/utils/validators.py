
import re
from decimal import Decimal, InvalidOperation
from email_validator import validate_email, EmailNotValidError


def validate_required_text(value, field_name, max_length=255):
    if not isinstance(value, str):
        raise ValueError(f"{field_name} is required.")

    value = value.strip()

    if not value:
        raise ValueError(f"{field_name} is required.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value


def validate_optional_text(value, field_name, max_length=1000):
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError(f"Invalid {field_name}.")

    value = value.strip()

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value or None


def validate_phone(phone):
    phone = validate_required_text(phone, "Phone number", 20)

    normalized = re.sub(r"[\s()-]", "", phone)

    if not re.fullmatch(r"\+?[0-9]{10,15}", normalized):
        raise ValueError("Invalid phone number.")

    return normalized


def validate_email_address(email):
    if email is None:
        return None

    email = validate_required_text(email, "Email address", 254)

    try:
        result = validate_email(
            email,
            check_deliverability=False
        )
        return result.normalized

    except EmailNotValidError as exc:
        raise ValueError("Invalid email address.") from exc


def validate_positive_integer(value, field_name, maximum=None):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer.")

    try:
        converted = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be an integer.")

    if str(converted) != str(value).strip():
        raise ValueError(f"{field_name} must be a whole number.")

    if converted < 1:
        raise ValueError(f"{field_name} must be at least 1.")

    if maximum is not None and converted > maximum:
        raise ValueError(
            f"{field_name} cannot exceed {maximum}."
        )

    return converted


def validate_non_negative_integer(value, field_name, maximum=None):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer.")

    try:
        converted = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be an integer.")

    if str(converted) != str(value).strip():
        raise ValueError(f"{field_name} must be a whole number.")

    if converted < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    if maximum is not None and converted > maximum:
        raise ValueError(
            f"{field_name} cannot exceed {maximum}."
        )

    return converted


def validate_decimal(value, field_name, minimum=None, maximum=None):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {field_name}.")

    if not amount.is_finite():
        raise ValueError(f"Invalid {field_name}.")

    if minimum is not None and amount < Decimal(str(minimum)):
        raise ValueError(f"{field_name} is too low.")

    if maximum is not None and amount > Decimal(str(maximum)):
        raise ValueError(f"{field_name} is too high.")

    return amount


def validate_choice(value, choices, field_name):
    if not isinstance(value, str):
        raise ValueError(f"Invalid {field_name}.")

    value = value.strip().lower()

    normalized_choices = {
        str(choice).lower() for choice in choices
    }

    if value not in normalized_choices:
        raise ValueError(f"Invalid {field_name}.")

    return value
