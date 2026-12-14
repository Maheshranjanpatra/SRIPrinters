from flask import Blueprint, jsonify
from sqlalchemy import select
from app.extensions import db
from app.models.payment import Payment

payment_bp = Blueprint("payment", __name__, url_prefix="/payment")

@payment_bp.get("/status/<string:payment_number>")
def payment_status(payment_number):
    payment = db.session.scalar(
        select(Payment).where(
            Payment.payment_number == payment_number
        )
    )

    if payment is None:
        return jsonify({
            "success": False,
            "message": "Payment not found."
        }), 404

    return jsonify({
        "success": True,
        "payment_number": payment.payment_number,
        "status": payment.payment_status,
        "amount": str(payment.amount)
    })
