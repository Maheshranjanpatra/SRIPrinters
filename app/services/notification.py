import logging
from decimal import Decimal, InvalidOperation

import requests
from flask import current_app
from flask_mail import Message

from app.extensions import mail

logger = logging.getLogger(__name__)


def _clean(value, limit=300):
    if value is None:
        return "-"

    text = str(value).replace("\r", " ").replace("\n", " ").strip()

    if not text:
        return "-"

    return text[:limit]


def _money(value):
    try:
        amount = Decimal(str(value))
        return f"₹{amount:,.2f}"
    except (InvalidOperation, TypeError, ValueError):
        return "Amount unavailable"


def _format_time(value):
    if not value:
        return "-"

    return value.strftime("%d %b %Y, %I:%M %p")


def _order_type_label(order_type):
    labels = {
        "print": "PRINT",
        "shop": "STATIONERY",
        "stationery": "STATIONERY",
        "service": "SERVICE",
    }

    return labels.get(str(order_type).lower(), "ORDER")


def send_telegram_message(message):
    if not current_app.config.get("TELEGRAM_ORDER_NOTIFICATIONS", True):
        return False

    token = str(current_app.config.get("TELEGRAM_BOT_TOKEN") or "").strip()

    chat_id = str(current_app.config.get("TELEGRAM_CHAT_ID") or "").strip()

    if not token or not chat_id:
        logger.warning("Telegram notification is not configured.")
        return False

    text = str(message).strip()

    if not text:
        return False

    if len(text) > 4000:
        text = text[:3950] + "\n\n[Message shortened]"

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=current_app.config.get("NOTIFICATION_TIMEOUT", 10),
        )

        try:
            result = response.json()
        except ValueError:
            logger.warning(
                "Telegram returned an invalid response. HTTP %s",
                response.status_code,
            )
            return False

        if not response.ok or not result.get("ok"):
            logger.warning(
                "Telegram rejected a notification: %s",
                result.get("description", "Unknown API error"),
            )
            return False

        return True

    except requests.RequestException as exc:
        logger.warning(
            "Telegram request failed: %s",
            type(exc).__name__,
        )
        return False


def send_email(subject, recipients, body, html=None):
    if isinstance(recipients, str):
        recipients = [recipients]

    recipients = [
        str(address).strip()
        for address in recipients
        if address and str(address).strip()
    ]

    if not recipients:
        return False

    sender = current_app.config.get("MAIL_DEFAULT_SENDER")

    if not sender or not current_app.config.get("MAIL_USERNAME"):
        return False

    try:
        message = Message(
            subject=str(subject),
            recipients=recipients,
            body=str(body),
            html=html,
            sender=sender,
        )

        mail.send(message)
        return True

    except Exception:
        logger.exception("Failed to send email notification.")
        return False


def _shop_name():
    from app.services.settings import get_website_setting

    return get_website_setting(
        "shop_name",
        current_app.config.get("SHOP_NAME", "SRI Printers"),
    )


def notify_order_created(order, order_type):
    kind = _order_type_label(order_type)
    is_store_pickup = (
        getattr(order, "is_store_pickup", False)
        or str(getattr(order, "delivery_address", "")).strip()
        == "In-store pickup at SRI Printers"
    )

    lines = [
        "NEW ORDER RECEIVED",
        "",
        f"Shop: {_clean(_shop_name())}",
        f"Category: {kind}",
        f"Order ID: {_clean(order.order_number)}",
        f"Date: {_format_time(order.created_at)}",
        "",
        "CUSTOMER",
        f"Name: {_clean(order.customer_name)}",
        f"Phone: {_clean(order.customer_phone)}",
        "",
        "ORDER DETAILS",
    ]

    if order_type == "print":
        print_type = str(order.print_type or "bw").lower()

        if print_type in {"bw", "black_white", "black-and-white"}:
            print_type = "Black and white"
        elif print_type == "color":
            print_type = "Colour"
        else:
            print_type = print_type.replace("_", " ").title()

        lines.extend(
            [
                f"Print type: {print_type}",
                f"Pages: {_clean(order.page_count)}",
                f"Copies: {_clean(order.copies)}",
                f"Sides: {_clean(order.sides)}",
                f"Paper size: {_clean(order.paper_size)}",
            ]
        )

        if order.page_selection == "range":
            lines.append(
                f"Selected pages: {order.page_range_start} - {order.page_range_end}"
            )
        else:
            lines.append("Selected pages: All")

        files = getattr(order, "files", [])

        if files:
            lines.append("Documents:")
            for file in files[:6]:
                lines.append(f"- {_clean(file.original_filename, 100)}")

    elif order_type in {"shop", "stationery"}:
        lines.append("Items:")

        for item in getattr(order, "items", [])[:20]:
            lines.append(
                f"- {_clean(item.product_name, 100)} "
                f"x {item.quantity} = {_money(item.line_total)}"
            )

        lines.extend(
            [
                "",
                f"Subtotal: {_money(order.subtotal)}",
            ]
        )

        if is_store_pickup:
            lines.append("Fulfilment: Customer pickup at SRI Printers")
        else:
            lines.extend(
                [
                    f"Delivery charge: {_money(order.delivery_charge)}",
                    f"Delivery address: {_clean(order.delivery_address, 500)}",
                ]
            )

            if order.road_distance_km is not None:
                lines.append(f"Road distance: {_clean(order.road_distance_km)} km")

            if order.estimated_duration_seconds is not None:
                minutes = max(
                    1,
                    round(order.estimated_duration_seconds / 60),
                )
                lines.append(f"Estimated delivery time: {minutes} minutes")

        if order.customer_note:
            lines.append(f"Customer note: {_clean(order.customer_note, 400)}")

    lines.extend(
        [
            "",
            f"Total: {_money(order.total_amount)}",
            f"Payment: {_clean(order.payment_status).upper()}",
            f"Order status: {_clean(order.order_status).upper()}",
        ]
    )

    return send_telegram_message("\n".join(lines))


def notify_payment_status(order, payment):
    status = str(payment.payment_status).lower()

    titles = {
        "paid": "PAYMENT RECEIVED",
        "failed": "PAYMENT FAILED",
        "refunded": "REFUND COMPLETED",
        "partially_refunded": "PARTIAL REFUND RECORDED",
        "pending": "PAYMENT PENDING",
    }

    if order is None:
        order = payment.print_order or payment.shop_order

    if order is None:
        order_number = "-"
        customer_name = "-"
        customer_phone = "-"
        order_type = "ORDER"
    else:
        order_number = order.order_number
        customer_name = order.customer_name
        customer_phone = order.customer_phone
        order_type = "PRINT" if payment.print_order_id else "STATIONERY"

    amount = Decimal(str(payment.amount))
    refunded = Decimal(str(payment.refunded_amount or 0))
    remaining = amount - refunded

    lines = [
        titles.get(status, "PAYMENT UPDATE"),
        "",
        f"Shop: {_clean(_shop_name())}",
        f"Order category: {order_type}",
        f"Order ID: {_clean(order_number)}",
        f"Payment ID: {_clean(payment.payment_number)}",
        "",
        "CUSTOMER",
        f"Name: {_clean(customer_name)}",
        f"Phone: {_clean(customer_phone)}",
        "",
        f"Payment method: {_clean(payment.payment_method).upper()}",
        f"Payment amount: {_money(amount)}",
        f"Refunded amount: {_money(refunded)}",
        f"Net amount: {_money(remaining)}",
        f"Payment status: {status.upper()}",
    ]

    if payment.transaction_id:
        lines.append(f"Transaction reference: {_clean(payment.transaction_id, 150)}")

    event_time = (
        payment.refunded_at
        or payment.paid_at
        or payment.verified_at
        or payment.updated_at
    )

    lines.append(f"Updated: {_format_time(event_time)}")

    return send_telegram_message("\n".join(lines))


def notify_order_status(order, order_type, previous_status=None):
    lines = [
        "ORDER STATUS UPDATED",
        "",
        f"Shop: {_clean(_shop_name())}",
        f"Category: {_order_type_label(order_type)}",
        f"Order ID: {_clean(order.order_number)}",
        f"Customer: {_clean(order.customer_name)}",
        f"Phone: {_clean(order.customer_phone)}",
    ]

    if previous_status is not None:
        lines.append(f"Previous status: {_clean(previous_status).upper()}")

    lines.extend(
        [
            f"New status: {_clean(order.order_status).upper()}",
            f"Payment: {_clean(order.payment_status).upper()}",
            f"Total: {_money(order.total_amount)}",
        ]
    )

    return send_telegram_message("\n".join(lines))
