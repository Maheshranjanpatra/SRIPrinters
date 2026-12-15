import json
import secrets
import urllib.error
import urllib.request
from decimal import Decimal, ROUND_HALF_UP

from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.product import Product
from app.models.shop_order import ShopOrder
from app.models.payment import Payment
from app.services.order import create_shop_order
from app.services.payment import create_payment


shop_bp = Blueprint("shop", __name__, url_prefix="/stationery")


def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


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
            Product.id.in_(list(quantities)),
            Product.is_active.is_(True)
        )
    ).all()

    product_map = {product.id: product for product in products}

    if len(product_map) != len(quantities):
        raise ValueError("One or more products are no longer available.")

    return product_map


def calculate_road_distance(destination):
    api_key = current_app.config.get("GOOGLE_MAPS_API_KEY")

    if not api_key:
        raise RuntimeError("Google Maps Routes API is not configured.")

    origin = {
        "location": {
            "latLng": {
                "latitude": float(current_app.config["SHOP_LATITUDE"]),
                "longitude": float(current_app.config["SHOP_LONGITUDE"])
            }
        }
    }

    payload = {
        "origin": origin,
        "destination": {
            "address": destination
        },
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE"
    }

    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        "https://routes.googleapis.com/directions/v2:computeRoutes",
        data=data,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "routes.distanceMeters"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError) as exc:
        current_app.logger.exception("Road distance request failed")
        raise RuntimeError("Unable to calculate delivery distance.") from exc

    routes = result.get("routes") or []

    if not routes or "distanceMeters" not in routes[0]:
        raise RuntimeError("No driving route was found for this address.")

    distance_km = Decimal(
        str(routes[0]["distanceMeters"])
    ) / Decimal("1000")

    return distance_km.quantize(Decimal("0.01"))


def calculate_delivery_charge(distance_km):
    base = Decimal(str(current_app.config["DELIVERY_BASE_PRICE"]))
    per_km = Decimal(str(current_app.config["DELIVERY_PRICE_PER_KM"]))

    return money(base + distance_km * per_km)


def build_quote(items, address):
    quantities = parse_cart(items)
    products = get_cart_products(quantities)

    subtotal = Decimal("0.00")
    quote_items = []

    for product_id, quantity in quantities.items():
        product = products[product_id]
        unit_price = money(product.price)
        line_total = money(unit_price * quantity)
        subtotal += line_total

        quote_items.append({
            "id": product.id,
            "name": product.name,
            "quantity": quantity,
            "unit_price": float(unit_price),
            "line_total": float(line_total)
        })

    subtotal = money(subtotal)
    distance = calculate_road_distance(address)
    delivery_charge = calculate_delivery_charge(distance)
    total = money(subtotal + delivery_charge)

    return {
        "items": quote_items,
        "subtotal": float(subtotal),
        "distance_km": float(distance),
        "delivery_charge": float(delivery_charge),
        "total": float(total)
    }


@shop_bp.get("/")
def stationery():
    return render_template("pages/stationery.html")


@shop_bp.get("/cart")
def cart():
    saved_address = ""

    if current_user.is_authenticated:
        saved_address = current_user.delivery_address or ""

    return render_template(
        "pages/cart.html",
        saved_address=saved_address
    )


@shop_bp.get("/checkout")
def checkout():
    if not current_user.is_authenticated or getattr(
        current_user, "is_admin", False
    ):
        return redirect(
            url_for("account.login", next=url_for("shop.checkout"))
        )

    return render_template(
        "pages/checkout.html",
        customer=current_user
    )


@shop_bp.get("/api/products")
def product_catalogue():
    products = db.session.scalars(
        select(Product)
        .where(Product.is_active.is_(True))
        .order_by(Product.name.asc())
    ).all()

    result = []

    for product in products:
        category = product.category

        result.append({
            "id": product.id,
            "title": product.name,
            "description": product.description or "",
            "price": float(product.price),
            "category": category.slug if category else "other",
            "categoryLabel": category.name if category else "OTHER",
            "icon": "document"
        })

    return jsonify({"success": True, "products": result})


@shop_bp.post("/api/quote")
def cart_quote():
    data = request.get_json(silent=True) or {}
    address = str(data.get("address", "")).strip()

    if not address:
        return jsonify({
            "success": False,
            "message": "Enter your delivery address."
        }), 400

    try:
        quote = build_quote(
            data.get("items"),
            address
        )

        return jsonify({
            "success": True,
            "quote": quote
        })

    except ValueError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except RuntimeError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 503


@shop_bp.post("/api/place-order")
def place_order():
    if not current_user.is_authenticated or getattr(
        current_user, "is_admin", False
    ):
        return jsonify({
            "success": False,
            "message": "Please sign in to place your order.",
            "redirect": url_for(
                "account.login",
                next=url_for("shop.checkout")
            )
        }), 401

    if not getattr(current_user, "profile_completed", False):
        return jsonify({
            "success": False,
            "message": "Complete your profile before placing an order.",
            "redirect": url_for("account.complete_profile")
        }), 403

    data = request.get_json(silent=True) or {}

    customer_name = str(
        data.get("customer_name") or current_user.name or ""
    ).strip()

    customer_phone = str(
        data.get("customer_phone") or current_user.phone or ""
    ).strip()

    address = str(data.get("address") or "").strip()
    note = str(data.get("note") or "").strip()

    if not customer_name or len(customer_name) > 150:
        return jsonify({
            "success": False,
            "message": "Enter a valid customer name."
        }), 400

    if not customer_phone or len(customer_phone) > 20:
        return jsonify({
            "success": False,
            "message": "Enter a valid phone number."
        }), 400

    if not address:
        return jsonify({
            "success": False,
            "message": "Enter your delivery address."
        }), 400

    try:
        quantities = parse_cart(data.get("items"))

        quote = build_quote(
            data.get("items"),
            address
        )

        order_items = [
            {
                "product_id": product_id,
                "quantity": quantity
            }
            for product_id, quantity in quantities.items()
        ]

        order = create_shop_order(
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=current_user.email,
            delivery_address=address,
            customer_note=note or None,
            items=order_items,
            delivery_charge=Decimal(
                str(quote["delivery_charge"])
            )
        )

        payment = create_payment(
            payment_number=f"DEMO-{secrets.token_hex(10).upper()}",
            payment_method="other",
            amount=order.total_amount,
            shop_order_id=order.id
        )

        session["last_shop_order"] = order.order_number

        return jsonify({
            "success": True,
            "order_number": order.order_number,
            "payment_number": payment.payment_number,
            "payment_url": url_for(
                "demo_payment.gateway_page",
                payment_number=payment.payment_number
            ),
            "order_url": url_for(
                "shop.order_confirmation",
                order_number=order.order_number
            )
        })

    except ValueError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except RuntimeError as exc:
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 503

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Stationery order creation failed"
        )

        return jsonify({
            "success": False,
            "message": "Unable to place your order right now."
        }), 500

@shop_bp.get("/order/<string:order_number>")
def order_confirmation(order_number):
    if not current_user.is_authenticated:
        return redirect(
            url_for("account.login", next=request.url)
        )

    if session.get("last_shop_order") != order_number:
        return "Order not found.", 404

    order = db.session.scalar(
        select(ShopOrder).where(
            ShopOrder.order_number == order_number
        )
    )

    if order is None:
        return "Order not found.", 404

    payment = db.session.scalar(
        select(Payment).where(
            Payment.shop_order_id == order.id
        )
    )

    return render_template(
        "pages/order_confirmation.html",
        order=order,
        payment=payment
    )
