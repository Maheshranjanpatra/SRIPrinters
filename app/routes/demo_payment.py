
from datetime import datetime, timezone

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    url_for
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.payment import Payment
from app.models.shop_order import ShopOrder
from app.services.payment import verify_payment, reject_payment
from app.utils.decorators import admin_required


demo_payment_bp = Blueprint(
    "demo_payment",
    __name__,
    url_prefix="/demo-payment"
)


@demo_payment_bp.get("/<string:payment_number>")
@admin_required
def payment_page(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number,
            Payment.payment_method == "other"
        )
    )

    if payment is None or payment.shop_order is None:
        abort(404)

    return render_template(
        "demo_payment.html",
        payment=payment,
        order=payment.shop_order
    )


@demo_payment_bp.post("/<string:payment_number>/received")
@admin_required
def payment_received(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number,
            Payment.payment_method == "other"
        )
    )

    if payment is None:
        abort(404)

    try:
        verify_payment(
            payment_id=payment.id,
            admin_id=current_user.id,
            verification_note="Manually marked as received using the demo payment gateway."
        )
        flash("Payment marked as received.", "success")

    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(
        url_for(
            "demo_payment.payment_page",
            payment_number=payment_number
        )
    )


@demo_payment_bp.post("/<string:payment_number>/not-received")
@admin_required
def payment_not_received(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number,
            Payment.payment_method == "other"
        )
    )

    if payment is None:
        abort(404)

    try:
        reject_payment(
            payment_id=payment.id,
            admin_id=current_user.id,
            reason="Manually marked as not received using the demo payment gateway."
        )
        flash("Payment marked as not received.", "success")

    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(
        url_for(
            "demo_payment.payment_page",
            payment_number=payment_number
        )
    )
