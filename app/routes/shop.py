import re
import secrets
from decimal import ROUND_HALF_UP, Decimal

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.payment import Payment
from app.models.product import Product
from app.models.shop_order import SHOP_PICKUP_LABEL, ShopOrder
from app.services.invoice import (
    generate_shop_invoice,
    verify_invoice_access_token,
)
from app.services.notification import notify_order_created
from app.services.order import create_shop_order
from app.services.payment import create_payment

shop_bp = Blueprint("shop", __name__, url_prefix="/stationery")


def remember_shop_access(order_number, payment_number):
    order_access = session.get("guest_shop_orders", [])
    payment_access = session.get("guest_shop_payments", [])

    if not isinstance(order_access, list):
        order_access = []

    if not isinstance(payment_access, list):
        payment_access = []

    session["guest_shop_orders"] = (order_access + [str(order_number)])[-12:]

    session["guest_shop_payments"] = (payment_access + [str(payment_number)])[-12:]

    session["last_shop_order"] = str(order_number)


def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def parse_cart(items):
    if not isinstance(items, list) or not items:
        raise ValueError("Your cart is empty.")

    quantities = {}

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid cart item.")

        try:
            product_id = int(item.get("id"))
            quantity = int(item.get("quantity"))
        except (TypeError, ValueError):
            raise ValueError("Invalid product or quantity.")

        if product_id < 1 or not 1 <= quantity <= 50:
            raise ValueError("Invalid product quantity.")

        quantities[product_id] = quantities.get(product_id, 0) + quantity

    if len(quantities) > 50:
        raise ValueError("Too many different products in your cart.")

    return quantities


def get_cart_products(quantities):
    products = db.session.scalars(
        select(Product).where(
            Product.id.in_(list(quantities)), Product.is_active.is_(True)
        )
    ).all()

    product_map = {product.id: product for product in products}

    if len(product_map) != len(quantities):
        raise ValueError("One or more products are no longer available.")

    return product_map


def build_quote(items, latitude, longitude):
    quantities = parse_cart(items)
    products = get_cart_products(quantities)

    subtotal = Decimal("0.00")
    quote_items = []

    for product_id, quantity in quantities.items():
        product = products[product_id]
        unit_price = money(product.price)
        line_total = money(unit_price * quantity)
        subtotal += line_total

        quote_items.append(
            {
                "id": product.id,
                "name": product.name,
                "quantity": quantity,
                "unit_price": float(unit_price),
                "line_total": float(line_total),
            }
        )

    subtotal = money(subtotal)

    route = calculate_road_route(latitude, longitude)
    delivery_charge = calculate_delivery_charge(route["distance_km"])

    total = money(subtotal + delivery_charge)

    return {
        "items": quote_items,
        "subtotal": float(subtotal),
        "distance_km": float(route["distance_km"]),
        "duration_seconds": route["duration_seconds"],
        "delivery_charge": float(delivery_charge),
        "total": float(total),
        "provider": route["provider"],
        "is_estimate": route["is_estimate"],
        "encoded_polyline": route["encoded_polyline"],
    }


@shop_bp.get("/")
def stationery():
    return render_template("pages/stationery.html")


@shop_bp.get("/cart")
def cart():
    return render_template("pages/cart.html")


@shop_bp.get("/checkout")
def checkout():
    return render_template("pages/checkout.html")


@shop_bp.get("/api/products")
def product_catalogue():
    products = db.session.scalars(
        select(Product).where(Product.is_active.is_(True)).order_by(Product.name.asc())
    ).all()

    result = []

    for product in products:
        category = product.category

        result.append(
            {
                "id": product.id,
                "title": product.name,
                "description": product.description or "",
                "price": float(product.price),
                "category": category.slug if category else "other",
                "categoryLabel": category.name if category else "OTHER",
                "icon": "document",
                "image_url": (
                    product.image_path
                    or url_for(
                        "static",
                        filename=f"images/items/{product.slug}.webp",
                    )
                ),
                "stock": (
                    product.inventory_record.quantity
                    if product.inventory_record is not None
                    else 0
                ),
                "available": product.is_in_stock,
            }
        )

    return jsonify({"success": True, "products": result})


@shop_bp.post("/api/place-order")
def place_order():
    data = request.get_json(silent=True) or {}

    customer_name = str(data.get("customer_name") or "").strip()
    customer_phone = str(data.get("customer_phone") or "").strip()

    if not customer_name or len(customer_name) > 150:
        return jsonify(
            {"success": False, "message": "Enter a valid customer name."}
        ), 400

    phone_digits = re.sub(r"\D", "", customer_phone)

    if len(phone_digits) == 12 and phone_digits.startswith("91"):
        phone_digits = phone_digits[2:]

    if not re.fullmatch(r"[6-9]\d{9}", phone_digits):
        return jsonify(
            {
                "success": False,
                "message": "Enter a valid 10-digit Indian mobile number.",
            }
        ), 400

    customer_phone = f"+91{phone_digits}"

    try:
        quantities = parse_cart(data.get("items"))

        order_items = [
            {
                "product_id": product_id,
                "quantity": quantity,
            }
            for product_id, quantity in quantities.items()
        ]

        order = create_shop_order(
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=None,
            delivery_address=SHOP_PICKUP_LABEL,
            customer_note=None,
            items=order_items,
            commit=False,
        )

        payment = create_payment(
            payment_number=f"DEMO-{secrets.token_hex(10).upper()}",
            payment_method="other",
            amount=order.total_amount,
            shop_order_id=order.id,
            commit=False,
        )

        db.session.commit()

        remember_shop_access(
            order.order_number,
            payment.payment_number,
        )

        notify_order_created(order, "shop")

        return jsonify(
            {
                "success": True,
                "order_number": order.order_number,
                "payment_number": payment.payment_number,
                "payment_url": url_for(
                    "demo_payment.gateway_page",
                    payment_number=payment.payment_number,
                ),
                "order_url": url_for(
                    "shop.order_confirmation",
                    order_number=order.order_number,
                ),
            }
        )

    except ValueError as exc:
        db.session.rollback()
        return jsonify({"success": False, "message": str(exc)}), 400

    except RuntimeError as exc:
        db.session.rollback()
        return jsonify({"success": False, "message": str(exc)}), 503

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Stationery order creation failed")

        return jsonify(
            {
                "success": False,
                "message": "Unable to prepare your order right now.",
            }
        ), 500


@shop_bp.get("/order/<string:order_number>")
def order_confirmation(order_number):
    order = db.session.scalar(
        select(ShopOrder).where(ShopOrder.order_number == order_number)
    )

    if order is None:
        abort(404)

    guest_orders = session.get("guest_shop_orders", [])
    session_owner = (
        isinstance(guest_orders, list) and order.order_number in guest_orders
    )

    if session.get("last_shop_order") == order.order_number:
        session_owner = True

    legacy_owner = (
        current_user.is_authenticated
        and not getattr(current_user, "is_admin", False)
        and bool(order.customer_email)
        and order.customer_email.strip().lower()
        == str(getattr(current_user, "email", "") or "").strip().lower()
    )

    if not session_owner and not legacy_owner:
        abort(404)

    payment = db.session.scalar(
        select(Payment).where(Payment.shop_order_id == order.id)
    )

    return render_template(
        "pages/order_confirmation.html",
        order=order,
        payment=payment,
    )


@shop_bp.get("/order/<string:order_number>/invoice")
def download_invoice(order_number):
    if current_user.is_authenticated and getattr(current_user, "is_admin", False):
        abort(404)

    order = db.session.scalar(
        select(ShopOrder).where(ShopOrder.order_number == order_number)
    )

    if order is None:
        abort(404)

    payment = db.session.scalar(
        select(Payment).where(Payment.shop_order_id == order.id)
    )

    if (
        payment is None
        or payment.payment_status != "paid"
        or order.payment_status != "paid"
    ):
        abort(404)

    token_owner = verify_invoice_access_token(
        request.args.get("token", ""),
        order.order_number,
        payment.payment_number,
    )

    guest_orders = session.get("guest_shop_orders", [])
    session_owner = (
        isinstance(guest_orders, list) and order.order_number in guest_orders
    )

    if session.get("last_shop_order") == order.order_number:
        session_owner = True

    legacy_owner = (
        current_user.is_authenticated
        and bool(order.customer_email)
        and order.customer_email.strip().lower()
        == str(getattr(current_user, "email", "") or "").strip().lower()
    )

    if not (token_owner or session_owner or legacy_owner):
        abort(404)

    invoice_pdf = generate_shop_invoice(order, payment)

    response = send_file(
        invoice_pdf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"INV-{order.order_number}.pdf",
    )

    response.headers["Cache-Control"] = "private, no-store, max-age=0"
    response.headers["Referrer-Policy"] = "no-referrer"

    return response
