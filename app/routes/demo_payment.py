from datetime import datetime, timezone

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.payment import Payment
from app.models.shop_order import ShopOrder
from app.services.inventory import deduct_stock_for_order
from app.services.notification import notify_payment_status
from app.services.payment import reject_payment, verify_payment
from app.utils.decorators import admin_required

demo_payment_bp = Blueprint("demo_payment", __name__, url_prefix="/demo-payment")


@demo_payment_bp.get("/<string:payment_number>")
@admin_required
def payment_page(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number, Payment.payment_method == "other"
        )
    )

    if payment is None or payment.shop_order is None:
        abort(404)

    return render_template(
        "demo_payment.html", payment=payment, order=payment.shop_order
    )


@demo_payment_bp.post("/<string:payment_number>/received")
@admin_required
def payment_received(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number, Payment.payment_method == "other"
        )
    )

    if payment is None:
        abort(404)

    try:
        verify_payment(
            payment_id=payment.id,
            admin_id=current_user.id,
            verification_note="Manually marked as received using the demo payment gateway.",
        )
        flash("Payment marked as received.", "success")

    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(url_for("demo_payment.payment_page", payment_number=payment_number))


@demo_payment_bp.post("/<string:payment_number>/not-received")
@admin_required
def payment_not_received(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number, Payment.payment_method == "other"
        )
    )

    if payment is None:
        abort(404)

    try:
        reject_payment(
            payment_id=payment.id,
            admin_id=current_user.id,
            reason="Manually marked as not received using the demo payment gateway.",
        )
        flash("Payment marked as not received.", "success")

    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(url_for("demo_payment.payment_page", payment_number=payment_number))


def get_customer_payment(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number,
            Payment.payment_method == "other",
        )
    )

    if payment is None:
        abort(404)

    order = payment.shop_order or payment.print_order

    if order is None:
        abort(404)

    signed_in_owner = (
        current_user.is_authenticated
        and not getattr(current_user, "is_admin", False)
        and bool(order.customer_email)
        and order.customer_email.strip().lower()
        == str(getattr(current_user, "email", "") or "").strip().lower()
    )

    if payment.shop_order is not None:
        guest_payments = session.get("guest_shop_payments", [])
        session_owner = (
            isinstance(guest_payments, list)
            and payment.payment_number in guest_payments
        )

        if not signed_in_owner and not session_owner:
            abort(404)

    else:
        guest_payments = session.get("guest_print_payments", [])
        session_owner = (
            isinstance(guest_payments, list)
            and payment.payment_number in guest_payments
        )

        if not signed_in_owner and not session_owner:
            abort(404)

    return payment, order


@demo_payment_bp.get("/gateway/<string:payment_number>")
def gateway_page(payment_number):
    if current_app.config["PAYMENT_MODE"] != "demo":
        abort(404)

    payment, order = get_customer_payment(payment_number)

    return render_template(
        "demo_gateway.html",
        payment=payment,
        order=order,
        order_type="shop" if payment.shop_order else "print",
        result=request.args.get("result", ""),
    )


@demo_payment_bp.post("/gateway/<string:payment_number>/complete/<string:result>")
def gateway_complete(payment_number, result):
    if current_app.config["PAYMENT_MODE"] != "demo":
        abort(404)

    if result not in {"success", "failed"}:
        abort(404)

    payment, order = get_customer_payment(payment_number)

    payment = db.session.scalar(
        select(Payment)
        .where(Payment.id == payment.id)
        .with_for_update()
    )

    if payment.payment_status != "pending":
        abort(409)

    now = datetime.now(timezone.utc)

    if result == "success":
        payment.payment_status = "paid"
        payment.paid_at = now
        payment.verification_note = (
            "Payment completed using the demo gateway simulation."
        )
        order.payment_status = "paid"

        if payment.shop_order_id is not None:
            deduct_stock_for_order(order.id, commit=False)

    else:
        payment.payment_status = "failed"
        payment.verification_note = "Payment failed using the demo gateway simulation."
        order.payment_status = "failed"

    payment.verified_at = now

    db.session.commit()

    notify_payment_status(order, payment)

    if result == "failed":
        return redirect(
            url_for(
                "demo_payment.gateway_page",
                payment_number=payment_number,
                result="failed",
            )
        )

    if payment.shop_order:
        session["last_shop_order"] = order.order_number

        return redirect(
            url_for("shop.order_confirmation", order_number=order.order_number)
        )

    return redirect(
        url_for("print.order_confirmation", order_number=order.order_number)
    )


@demo_payment_bp.post("/gateway/<string:payment_number>/retry")
def gateway_retry(payment_number):
    if current_app.config["PAYMENT_MODE"] != "demo":
        abort(404)

    payment, order = get_customer_payment(payment_number)

    payment = db.session.scalar(
        select(Payment)
        .where(Payment.id == payment.id)
        .with_for_update()
    )

    if payment.payment_status != "failed":
        abort(409)

    payment.payment_status = "pending"
    payment.verification_note = None
    payment.verified_at = None
    payment.paid_at = None
    order.payment_status = "pending"

    db.session.commit()

    notify_payment_status(order, payment)

    return redirect(url_for("demo_payment.gateway_page", payment_number=payment_number))
