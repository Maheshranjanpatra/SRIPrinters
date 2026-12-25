from flask import Blueprint, jsonify

from app.routes.demo_payment import get_customer_payment

payment_bp = Blueprint("payment", __name__, url_prefix="/payment")

@payment_bp.get("/status/<string:payment_number>")
def payment_status(payment_number):
    payment, _ = get_customer_payment(payment_number)

    return jsonify({
        "success": True,
        "payment_number": payment.payment_number,
        "status": payment.payment_status,
        "amount": str(payment.amount)
    })
