
import logging
from flask import current_app
from flask_mail import Message
import requests

from app.extensions import mail


logger = logging.getLogger(__name__)


def send_telegram_message(message):
    bot_token = current_app.config.get("TELEGRAM_BOT_TOKEN")
    chat_id = current_app.config.get("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        logger.warning("Telegram notification is not configured.")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": str(message),
        "disable_web_page_preview": True
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=current_app.config.get("NOTIFICATION_TIMEOUT", 10)
        )
        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            logger.error("Telegram rejected a notification.")
            return False

        return True

    except requests.RequestException:
        logger.exception("Failed to send Telegram notification.")
        return False
    except ValueError:
        logger.exception("Invalid response from Telegram.")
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
        logger.warning("Email notification has no recipients.")
        return False

    sender = current_app.config.get("MAIL_DEFAULT_SENDER")

    if not sender or not current_app.config.get("MAIL_USERNAME"):
        logger.warning("Email notification is not configured.")
        return False

    try:
        message = Message(
            subject=str(subject),
            recipients=recipients,
            body=str(body),
            html=html,
            sender=sender
        )

        mail.send(message)
        return True

    except Exception:
        logger.exception("Failed to send email notification.")
        return False


def notify_order_created(order, order_type):
    shop_name = current_app.config["SHOP_NAME"]

    if order_type not in {"print", "shop"}:
        raise ValueError("Invalid order type.")

    message = (
        f"New {order_type} order received\n\n"
        f"Shop: {shop_name}\n"
        f"Order ID: {order.order_number}\n"
        f"Customer: {order.customer_name}\n"
        f"Phone: {order.customer_phone}\n"
        f"Amount: ₹{order.total_amount}\n"
        f"Payment status: {order.payment_status}\n"
        f"Order status: {order.order_status}"
    )

    telegram_enabled = current_app.config.get(
        "TELEGRAM_ORDER_NOTIFICATIONS",
        True
    )

    if telegram_enabled:
        send_telegram_message(message)

    customer_email = getattr(order, "customer_email", None)

    if customer_email:
        subject = f"Order received - {order.order_number}"

        body = (
            f"Hello {order.customer_name},\n\n"
            f"Your order has been received successfully.\n\n"
            f"Order ID: {order.order_number}\n"
            f"Order type: {order_type}\n"
            f"Amount: ₹{order.total_amount}\n"
            f"Order status: {order.order_status}\n"
            f"Payment status: {order.payment_status}\n\n"
            f"Thank you for choosing {shop_name}."
        )

        send_email(subject, customer_email, body)


def notify_payment_status(order, payment):
    shop_name = current_app.config["SHOP_NAME"]

    message = (
        f"Payment update\n\n"
        f"Shop: {shop_name}\n"
        f"Order ID: {order.order_number}\n"
        f"Payment ID: {payment.payment_number}\n"
        f"Amount: ₹{payment.amount}\n"
        f"Payment status: {payment.payment_status}"
    )

    send_telegram_message(message)

    customer_email = getattr(order, "customer_email", None)

    if customer_email:
        body = (
            f"Hello {order.customer_name},\n\n"
            f"Your payment status has been updated.\n\n"
            f"Order ID: {order.order_number}\n"
            f"Payment ID: {payment.payment_number}\n"
            f"Amount: ₹{payment.amount}\n"
            f"Payment status: {payment.payment_status}\n\n"
            f"Thank you for choosing {shop_name}."
        )

        send_email(
            f"Payment update - {order.order_number}",
            customer_email,
            body
        )


def notify_order_status(order, order_type):
    shop_name = current_app.config["SHOP_NAME"]

    if order_type not in {"print", "shop"}:
        raise ValueError("Invalid order type.")

    message = (
        f"Order status update\n\n"
        f"Shop: {shop_name}\n"
        f"Order ID: {order.order_number}\n"
        f"Customer: {order.customer_name}\n"
        f"Order status: {order.order_status}"
    )

    send_telegram_message(message)

    customer_email = getattr(order, "customer_email", None)

    if customer_email:
        body = (
            f"Hello {order.customer_name},\n\n"
            f"Your order status has been updated.\n\n"
            f"Order ID: {order.order_number}\n"
            f"Order type: {order_type}\n"
            f"Current status: {order.order_status}\n\n"
            f"Thank you for choosing {shop_name}."
        )

        send_email(
            f"Order status update - {order.order_number}",
            customer_email,
            body
        )
