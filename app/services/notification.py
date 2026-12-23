import logging
from decimal import Decimal, InvalidOperation
from html import escape

import requests
from flask import current_app, url_for
from flask_mail import Message

from app.extensions import mail

logger = logging.getLogger(__name__)


def _clean(value, limit=300):
    if value is None:
        return "-"

    text = str(value).replace("\r", " ").replace("\n", " ").replace("\x00", " ").strip()

    return text[:limit] if text else "-"


def _html(value, limit=300):
    return escape(_clean(value, limit), quote=False)


def _money(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite():
            raise InvalidOperation
        return f"₹{amount:,.2f}"
    except (InvalidOperation, TypeError, ValueError):
        return "Amount unavailable"


def _format_time(value):
    if not value:
        return "-"

    return value.strftime("%d %b %Y • %I:%M %p")


def _order_type_label(order_type):
    labels = {
        "print": "PRINT",
        "shop": "STATIONERY",
        "stationery": "STATIONERY",
        "service": "SERVICE",
    }

    return labels.get(str(order_type).lower(), "ORDER")


def _invoice_download_url(order, payment):
    if order is None or not payment.shop_order_id:
        return None

    try:
        from app.services.invoice import create_invoice_access_token

        token = create_invoice_access_token(order, payment)

        path = url_for(
            "shop.download_invoice",
            order_number=order.order_number,
            token=token,
        )

        public_base_url = (
            str(current_app.config.get("PUBLIC_BASE_URL") or "").strip().rstrip("/")
        )

        if public_base_url:
            return f"{public_base_url}{path}"

        return url_for(
            "shop.download_invoice",
            order_number=order.order_number,
            token=token,
            _external=True,
        )

    except Exception:
        logger.exception("Unable to create the invoice download link.")
        return None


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

    if len(text) > 3900:
        lines = text.splitlines()

        while lines and len("\n".join(lines)) > 3800:
            lines.pop()

        lines.extend(["", "<i>Additional details omitted.</i>"])
        text = "\n".join(lines)

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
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
    kind = str(order_type).lower()
    is_print = kind == "print"

    is_store_pickup = (
        getattr(order, "is_store_pickup", False)
        or str(getattr(order, "delivery_address", "")).strip()
        == "In-store pickup at SRI Printers"
    )

    lines = [
        "🧾 <b>NEW ORDER RECEIVED</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"🏪 <b>{_html(_shop_name())}</b>",
        "",
        "📋 <b>ORDER OVERVIEW</b>",
        f"🆔 <b>Order ID:</b> <code>{_html(order.order_number, 70)}</code>",
        f"📦 <b>Category:</b> {_order_type_label(kind)}",
        f"🕒 <b>Received:</b> {_format_time(order.created_at)}",
        "",
        "👤 <b>CUSTOMER DETAILS</b>",
        f"Name: {_html(getattr(order, 'customer_name', None))}",
        f"Phone: {_html(getattr(order, 'customer_phone', None))}",
    ]

    if is_print:
        print_type = str(getattr(order, "print_type", "bw") or "bw").lower()

        if print_type in {"bw", "black_white", "black-and-white"}:
            print_type = "Black & White"
        elif print_type == "color":
            print_type = "Colour"
        else:
            print_type = print_type.replace("_", " ").title()

        lines.extend(
            [
                "",
                "🖨️ <b>PRINT DETAILS</b>",
                f"Print type: {_html(print_type)}",
                f"Pages: {_html(order.page_count)}",
                f"Copies: {_html(order.copies)}",
                f"Sides: {_html(order.sides).title()}",
                f"Paper size: {_html(order.paper_size)}",
            ]
        )

        if order.page_selection == "range":
            lines.append(
                f"Selected pages: {order.page_range_start} – {order.page_range_end}"
            )
        else:
            lines.append("Selected pages: All")

        if getattr(order, "instructions", None):
            lines.append(f"Instructions: {_html(order.instructions, 300)}")

        files = getattr(order, "files", []) or []

        if files:
            lines.extend(["", "📄 <b>UPLOADED DOCUMENTS</b>"])

            for file in files[:6]:
                lines.append(f"• {_html(file.original_filename, 100)}")

    elif kind in {"shop", "stationery"}:
        lines.extend(["", "🛍️ <b>ORDERED ITEMS</b>"])

        items = getattr(order, "items", []) or []

        for item in items[:20]:
            lines.append(
                f"• {_html(item.product_name, 100)} "
                f"× {item.quantity} — {_money(item.line_total)}"
            )

        lines.extend(
            [
                "",
                "🚚 <b>FULFILMENT DETAILS</b>",
            ]
        )

        if is_store_pickup:
            lines.append("Method: In-store pickup")
        else:
            lines.extend(
                [
                    "Method: Home delivery",
                    f"Delivery address: {_html(order.delivery_address, 400)}",
                    f"Delivery charge: {_money(order.delivery_charge)}",
                ]
            )

            if order.road_distance_km is not None:
                lines.append(f"Distance: {_html(order.road_distance_km)} km")

            if order.estimated_duration_seconds is not None:
                minutes = max(
                    1,
                    round(order.estimated_duration_seconds / 60),
                )
                lines.append(f"Estimated delivery: {minutes} minutes")

        if order.customer_note:
            lines.append(f"Customer note: {_html(order.customer_note, 300)}")

        lines.append(f"Subtotal: {_money(order.subtotal)}")

    lines.extend(
        [
            "",
            "💰 <b>PAYMENT SUMMARY</b>",
            f"Total: <b>{_money(order.total_amount)}</b>",
            f"Payment: {_html(order.payment_status).upper()}",
            f"Order status: {_html(order.order_status).replace('_', ' ').upper()}",
            "",
            "<i>Please review this order in the admin dashboard.</i>",
        ]
    )

    return send_telegram_message("\n".join(lines))


def notify_payment_status(order, payment):
    status = str(payment.payment_status).lower()

    titles = {
        "paid": ("✅", "PAYMENT SUCCESSFUL"),
        "failed": ("❌", "PAYMENT FAILED"),
        "refunded": ("↩️", "REFUND COMPLETED"),
        "partially_refunded": ("⚠️", "PARTIAL REFUND"),
        "pending": ("⏳", "PAYMENT PENDING"),
    }

    emoji, title = titles.get(status, ("🔔", "PAYMENT UPDATE"))

    if order is None:
        order = payment.print_order or payment.shop_order

    if order is None:
        order_number = "-"
        customer_name = "-"
        customer_phone = "-"
        order_type = "ORDER"
    else:
        order_number = order.order_number
        customer_name = getattr(order, "customer_name", None)
        customer_phone = getattr(order, "customer_phone", None)
        order_type = "STATIONERY" if payment.shop_order_id else "PRINT"

    try:
        amount = Decimal(str(payment.amount or 0))
        refunded = Decimal(str(payment.refunded_amount or 0))
        remaining = amount - refunded
    except (InvalidOperation, TypeError, ValueError):
        amount = Decimal("0")
        refunded = Decimal("0")
        remaining = Decimal("0")

    lines = [
        f"{emoji} <b>{title}</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"🏪 <b>{_html(_shop_name())}</b>",
        "",
        "📋 <b>TRANSACTION DETAILS</b>",
        f"🆔 <b>Order ID:</b> <code>{_html(order_number, 70)}</code>",
        f"💳 <b>Payment ID:</b> <code>{_html(payment.payment_number, 70)}</code>",
        f"📦 <b>Category:</b> {order_type}",
        "",
        "👤 <b>CUSTOMER</b>",
        f"Name: {_html(customer_name)}",
        f"Phone: {_html(customer_phone)}",
        "",
        "💰 <b>PAYMENT BREAKDOWN</b>",
        f"Payment method: {_html(payment.payment_method).upper()}",
        f"Amount: <b>{_money(amount)}</b>",
        f"Refunded: {_money(refunded)}",
        f"Net amount: <b>{_money(remaining)}</b>",
        f"Status: <b>{_html(status).replace('_', ' ').upper()}</b>",
    ]

    if payment.transaction_id:
        lines.append(
            f"Transaction reference: <code>{_html(payment.transaction_id, 150)}</code>"
        )

    event_time = (
        payment.refunded_at
        or payment.paid_at
        or payment.verified_at
        or payment.updated_at
    )

    lines.append(f"🕒 <b>Updated:</b> {_format_time(event_time)}")

    if status == "paid" and payment.shop_order_id and order is not None:
        invoice_url = _invoice_download_url(order, payment)

        if invoice_url:
            lines.extend(
                [
                    "",
                    "📄 <b>INVOICE READY</b>",
                    f'📥 <a href="{escape(invoice_url, quote=True)}">Download Invoice PDF</a>',
                    "<i>Open the link to download the paid order invoice.</i>",
                ]
            )

    if status == "paid":
        lines.extend(
            [
                "",
                "✅ <i>Payment has been successfully recorded.</i>",
            ]
        )

    return send_telegram_message("\n".join(lines))


def notify_order_status(order, order_type, previous_status=None):
    status = str(order.order_status).lower()

    status_icons = {
        "pending": "⏳",
        "processing": "⚙️",
        "confirmed": "✅",
        "ready": "📦",
        "completed": "🎉",
        "cancelled": "❌",
        "shipped": "🚚",
        "delivered": "✅",
    }

    icon = status_icons.get(status, "🔔")

    lines = [
        f"{icon} <b>ORDER STATUS UPDATED</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"🏪 <b>{_html(_shop_name())}</b>",
        "",
        "📋 <b>ORDER INFORMATION</b>",
        f"🆔 <b>Order ID:</b> <code>{_html(order.order_number, 70)}</code>",
        f"📦 <b>Category:</b> {_order_type_label(order_type)}",
        f"👤 <b>Customer:</b> {_html(getattr(order, 'customer_name', None))}",
        f"📱 <b>Phone:</b> {_html(getattr(order, 'customer_phone', None))}",
        "",
        "🔄 <b>STATUS</b>",
    ]

    if previous_status is not None:
        lines.append(f"Previous: {_html(previous_status).replace('_', ' ').upper()}")

    lines.extend(
        [
            f"New status: <b>{_html(status).replace('_', ' ').upper()}</b>",
            f"Payment: {_html(order.payment_status).replace('_', ' ').upper()}",
            f"Total: <b>{_money(order.total_amount)}</b>",
        ]
    )

    return send_telegram_message("\n".join(lines))
