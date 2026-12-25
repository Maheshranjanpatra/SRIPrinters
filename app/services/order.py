import re
import secrets
from decimal import Decimal

from flask import current_app
from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService
from app.models.service_order import ServiceOrder


def _validate_text(value, field_name, maximum_length, required=True):
    text = str(value or "").strip()

    if required and not text:
        raise ValueError(f"A valid {field_name} is required.")

    if len(text) > maximum_length:
        raise ValueError(f"{field_name} is too long.")

    return text


def _validate_phone(value):
    phone = _validate_text(value, "phone number", 20)
    digits = re.sub(r"\D", "", phone)

    if len(digits) < 10 or len(digits) > 15:
        raise ValueError("Enter a valid phone number.")

    return phone


def _validate_email(value):
    email = _validate_text(value, "email address", 255, required=False)

    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")

    return email.lower() if email else None


def _generate_service_order_number():
    prefix = str(current_app.config.get("ORDER_ID_PREFIX", "SRI")).strip()[:10]
    return f"{prefix}-SVC-{secrets.token_hex(4).upper()}"


def create_service_order(
    service_id,
    customer_name,
    customer_phone,
    customer_email,
    request_details,
):
    if isinstance(service_id, bool) or not isinstance(service_id, int) or service_id < 1:
        raise ValueError("A valid service is required.")

    service = db.session.scalar(
        select(BusinessService)
        .where(
            BusinessService.id == service_id,
            BusinessService.is_active.is_(True),
        )
        .with_for_update()
    )

    if service is None:
        raise ValueError("The selected service is unavailable.")

    customer_name = _validate_text(customer_name, "customer name", 150)
    customer_phone = _validate_phone(customer_phone)
    customer_email = _validate_email(customer_email)
    request_details = _validate_text(request_details, "request details", 5000)

    order = None

    for _ in range(5):
        order_number = _generate_service_order_number()
        existing = db.session.scalar(
            select(ServiceOrder).where(ServiceOrder.order_number == order_number)
        )

        if existing is not None:
            continue

        order = ServiceOrder(
            order_number=order_number,
            service_id=service.id,
            service_name=service.name,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            request_details=request_details,
            total_amount=Decimal("0.00"),
            payment_status="not_required",
        )
        db.session.add(order)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return order

    raise RuntimeError("Unable to generate a unique service order number.")
