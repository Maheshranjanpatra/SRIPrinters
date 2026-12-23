from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import select

from app.extensions import db
from app.models.payment import Payment
from app.models.print_order import PrintOrder
from app.models.shop_order import ShopOrder
from app.services.inventory import (
    deduct_stock_for_order,
    restore_stock_for_order,
)
from app.services.notification import notify_payment_status

VALID_PAYMENT_METHODS = {"upi", "cash", "card", "other"}

VALID_PAYMENT_STATUSES = {"pending", "paid", "failed", "refunded", "partially_refunded"}


def _to_decimal(value, field_name):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {field_name}.")

    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{field_name} cannot be negative or invalid.")

    return amount.quantize(Decimal("0.01"))


def _get_order(print_order_id=None, shop_order_id=None):
    if bool(print_order_id) == bool(shop_order_id):
        raise ValueError("Provide exactly one print order ID or shop order ID.")

    if print_order_id is not None:
        if (
            isinstance(print_order_id, bool)
            or not isinstance(print_order_id, int)
            or print_order_id < 1
        ):
            raise ValueError("Invalid print order ID.")

        order = db.session.scalar(
            select(PrintOrder).where(PrintOrder.id == print_order_id).with_for_update()
        )

        if order is None:
            raise ValueError("Print order not found.")

        return order, "print"

    if (
        isinstance(shop_order_id, bool)
        or not isinstance(shop_order_id, int)
        or shop_order_id < 1
    ):
        raise ValueError("Invalid shop order ID.")

    order = db.session.scalar(
        select(ShopOrder).where(ShopOrder.id == shop_order_id).with_for_update()
    )

    if order is None:
        raise ValueError("Shop order not found.")

    return order, "shop"


def create_payment(
    payment_number,
    payment_method,
    amount,
    print_order_id=None,
    shop_order_id=None,
    transaction_id=None,
    commit=True,
):
    payment_number = str(payment_number).strip()
    payment_method = str(payment_method).strip().lower()

    if not payment_number or len(payment_number) > 50:
        raise ValueError("A valid payment number is required.")

    if payment_method not in VALID_PAYMENT_METHODS:
        raise ValueError("Invalid payment method.")

    amount = _to_decimal(amount, "Payment amount")

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    if transaction_id is not None:
        transaction_id = str(transaction_id).strip()

        if not transaction_id or len(transaction_id) > 150:
            raise ValueError("Invalid transaction ID.")

    order, order_type = _get_order(
        print_order_id=print_order_id, shop_order_id=shop_order_id
    )

    if amount != Decimal(str(order.total_amount)).quantize(Decimal("0.01")):
        raise ValueError("Payment amount does not match the order total.")

    existing_payment = db.session.scalar(
        select(Payment).where(Payment.payment_number == payment_number)
    )

    if existing_payment:
        raise ValueError("Payment number already exists.")

    payment = Payment(
        payment_number=payment_number,
        print_order_id=order.id if order_type == "print" else None,
        shop_order_id=order.id if order_type == "shop" else None,
        payment_method=payment_method,
        transaction_id=transaction_id,
        amount=amount,
        payment_status="pending",
    )

    db.session.add(payment)

    if commit:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
    else:
        db.session.flush()

    return payment


def verify_payment(payment_id, admin_id, transaction_id=None, verification_note=None):
    if (
        isinstance(payment_id, bool)
        or not isinstance(payment_id, int)
        or payment_id < 1
    ):
        raise ValueError("Invalid payment ID.")

    if isinstance(admin_id, bool) or not isinstance(admin_id, int) or admin_id < 1:
        raise ValueError("Invalid admin ID.")

    payment = db.session.scalar(
        select(Payment).where(Payment.id == payment_id).with_for_update()
    )

    if payment is None:
        raise ValueError("Payment not found.")

    if payment.payment_status == "paid":
        raise ValueError("Payment has already been verified.")

    if payment.payment_status != "pending":
        raise ValueError("Only pending payments can be verified.")

    if transaction_id is not None:
        transaction_id = str(transaction_id).strip()

        if not transaction_id or len(transaction_id) > 150:
            raise ValueError("Invalid transaction ID.")

        payment.transaction_id = transaction_id

    if verification_note is not None:
        verification_note = str(verification_note).strip()

        if len(verification_note) > 2000:
            raise ValueError("Verification note is too long.")

    payment.payment_status = "paid"
    payment.verified_by = admin_id
    payment.verification_note = verification_note or None
    payment.paid_at = datetime.now(timezone.utc)
    payment.verified_at = datetime.now(timezone.utc)

    order = payment.print_order or payment.shop_order

    if order is None:
        raise ValueError("Associated order not found.")

    order.payment_status = "paid"

    if payment.shop_order_id is not None:
        deduct_stock_for_order(order.id, commit=False)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    notify_payment_status(order, payment)
    return payment


def reject_payment(payment_id, admin_id, reason):
    if (
        isinstance(payment_id, bool)
        or not isinstance(payment_id, int)
        or payment_id < 1
    ):
        raise ValueError("Invalid payment ID.")

    if isinstance(admin_id, bool) or not isinstance(admin_id, int) or admin_id < 1:
        raise ValueError("Invalid admin ID.")

    reason = str(reason).strip()

    if not reason or len(reason) > 2000:
        raise ValueError("A valid rejection reason is required.")

    payment = db.session.scalar(
        select(Payment).where(Payment.id == payment_id).with_for_update()
    )

    if payment is None:
        raise ValueError("Payment not found.")

    if payment.payment_status != "pending":
        raise ValueError("Only pending payments can be rejected.")

    payment.payment_status = "failed"
    payment.verified_by = admin_id
    payment.verification_note = reason
    payment.verified_at = datetime.now(timezone.utc)

    order = payment.print_order or payment.shop_order

    if order is not None:
        order.payment_status = "failed"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    notify_payment_status(order, payment)
    return payment


def record_refund(payment_id, admin_id, refund_amount, note=None):
    if (
        isinstance(payment_id, bool)
        or not isinstance(payment_id, int)
        or payment_id < 1
    ):
        raise ValueError("Invalid payment ID.")

    if isinstance(admin_id, bool) or not isinstance(admin_id, int) or admin_id < 1:
        raise ValueError("Invalid admin ID.")

    refund_amount = _to_decimal(refund_amount, "Refund amount")

    if refund_amount <= 0:
        raise ValueError("Refund amount must be greater than zero.")

    if note is not None:
        note = str(note).strip()

        if len(note) > 2000:
            raise ValueError("Refund note is too long.")

    payment = db.session.scalar(
        select(Payment).where(Payment.id == payment_id).with_for_update()
    )

    if payment is None:
        raise ValueError("Payment not found.")

    if payment.payment_status not in {"paid", "partially_refunded"}:
        raise ValueError("Only successful payments can be refunded.")

    current_refund = Decimal(str(payment.refunded_amount))
    remaining_amount = Decimal(str(payment.amount)) - current_refund

    if refund_amount > remaining_amount:
        raise ValueError("Refund exceeds the remaining paid amount.")

    payment.refunded_amount = (current_refund + refund_amount).quantize(Decimal("0.01"))

    payment.payment_status = (
        "refunded"
        if payment.refunded_amount == payment.amount
        else "partially_refunded"
    )

    payment.verified_by = admin_id
    payment.verification_note = note or payment.verification_note
    payment.refunded_at = datetime.now(timezone.utc)

    order = payment.print_order or payment.shop_order

    if order is not None:
        order.payment_status = payment.payment_status

        if (
            payment.shop_order_id is not None
            and payment.payment_status == "refunded"
        ):
            restore_stock_for_order(order.id, commit=False)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    notify_payment_status(order, payment)
    return payment
