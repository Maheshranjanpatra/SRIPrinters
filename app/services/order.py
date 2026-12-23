
import secrets
from decimal import Decimal, InvalidOperation

from flask import current_app
from sqlalchemy import select

from app.extensions import db
from app.models.print_order import PrintOrder
from app.models.shop_order import ShopOrder
from app.models.shop_order_item import ShopOrderItem
from app.models.service_order import ServiceOrder
from app.models.business import BusinessService
from app.models.inventory import Inventory
from app.models.product import Product

from .print import prepare_print_order_data


def _generate_order_number():
    prefix = current_app.config["ORDER_ID_PREFIX"]

    return f"{prefix}-{secrets.token_hex(6).upper()}"


def _save_order(order):
    try:
        db.session.add(order)
        db.session.commit()
        return order
    except Exception:
        db.session.rollback()
        raise


def create_print_order(commit=True, **order_data):
    order_number = _generate_order_number()

    prepared_data = prepare_print_order_data(
        order_number=order_number,
        **order_data
    )

    order = PrintOrder(**prepared_data)

    if commit:
        return _save_order(order)

    db.session.add(order)
    db.session.flush()
    return order


def create_service_order(
    service_id,
    customer_name,
    customer_phone,
    request_details,
    customer_email=None,
):
    service = db.session.get(BusinessService, service_id)
    if service is None or not service.is_active:
        raise ValueError("Select a valid active service.")

    customer_name = str(customer_name).strip()
    customer_phone = str(customer_phone).strip()
    request_details = str(request_details).strip()

    if not customer_name or len(customer_name) > 150:
        raise ValueError("A valid customer name is required.")
    if not customer_phone or len(customer_phone) > 20:
        raise ValueError("A valid customer phone number is required.")
    if not request_details or len(request_details) > 5000:
        raise ValueError("Please provide the service request details.")

    if customer_email:
        customer_email = str(customer_email).strip().lower()
        if len(customer_email) > 255:
            raise ValueError("Email address is too long.")
    else:
        customer_email = None

    order = ServiceOrder(
        order_number=_generate_order_number(),
        service_id=service.id,
        service_name=service.name,
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=customer_email,
        request_details=request_details,
    )
    db.session.add(order)
    db.session.commit()
    return order


def _to_decimal(value, field_name):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {field_name}.")

    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{field_name} cannot be negative or invalid.")

    return amount.quantize(Decimal("0.01"))


def create_shop_order(
    customer_name,
    customer_phone,
    delivery_address,
    items,
    customer_email=None,
    customer_note=None,
    delivery_charge=Decimal("0.00"),
    delivery_latitude=None,
    delivery_longitude=None,
    road_distance_km=None,
    estimated_duration_seconds=None,
    routing_provider=None,
    commit=True,
):
    customer_name = str(customer_name).strip()
    customer_phone = str(customer_phone).strip()
    delivery_address = str(delivery_address).strip()

    if not customer_name or len(customer_name) > 150:
        raise ValueError("A valid customer name is required.")

    if not customer_phone or len(customer_phone) > 20:
        raise ValueError("A valid customer phone number is required.")

    if not delivery_address:
        raise ValueError("Delivery address is required.")

    if len(delivery_address) > 5000:
        raise ValueError("Delivery address is too long.")

    if customer_email:
        customer_email = str(customer_email).strip().lower()

        if len(customer_email) > 255:
            raise ValueError("Email address is too long.")

    if customer_note is not None:
        customer_note = str(customer_note).strip()

        if len(customer_note) > 5000:
            raise ValueError("Customer note is too long.")

    if not isinstance(items, (list, tuple)) or not items:
        raise ValueError("The shopping cart is empty.")

    delivery_charge = _to_decimal(
        delivery_charge,
        "Delivery charge"
    )

    route_values = (
        delivery_latitude,
        delivery_longitude,
        road_distance_km,
        estimated_duration_seconds
    )

    if any(value is not None for value in route_values):
        if not all(value is not None for value in route_values):
            raise ValueError("Incomplete delivery route information.")

        try:
            delivery_latitude = Decimal(str(delivery_latitude))
            delivery_longitude = Decimal(str(delivery_longitude))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError("Invalid delivery coordinates.")

        if (
            not delivery_latitude.is_finite()
            or not Decimal("-90") <= delivery_latitude <= Decimal("90")
        ):
            raise ValueError("Invalid delivery latitude.")

        if (
            not delivery_longitude.is_finite()
            or not Decimal("-180") <= delivery_longitude <= Decimal("180")
        ):
            raise ValueError("Invalid delivery longitude.")

        road_distance_km = _to_decimal(
            road_distance_km,
            "Road distance"
        )

        if (
            isinstance(estimated_duration_seconds, bool)
            or not isinstance(estimated_duration_seconds, int)
            or not 0 <= estimated_duration_seconds <= 86400
        ):
            raise ValueError("Invalid estimated delivery duration.")

    if routing_provider is not None:
        routing_provider = str(routing_provider).strip().lower()
        if routing_provider not in {"local", "google"}:
            raise ValueError("Invalid routing provider.")

    requested_quantities = {}

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid shopping cart item.")

        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if isinstance(product_id, bool) or not isinstance(product_id, int):
            raise ValueError("Invalid product ID.")

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError("Invalid product quantity.")

        if product_id < 1 or quantity < 1:
            raise ValueError("Invalid product ID or quantity.")

        requested_quantities[product_id] = (
            requested_quantities.get(product_id, 0) + quantity
        )

    product_ids = list(requested_quantities.keys())

    products = db.session.scalars(
        select(Product)
        .where(
            Product.id.in_(product_ids),
            Product.is_active.is_(True)
        )
        .with_for_update()
    ).all()

    inventories = db.session.scalars(
        select(Inventory)
        .where(Inventory.product_id.in_(product_ids))
        .order_by(Inventory.product_id.asc())
        .with_for_update()
    ).all()

    inventories_by_product = {
        inventory.product_id: inventory
        for inventory in inventories
    }

    products_by_id = {
        product.id: product
        for product in products
    }

    if len(products_by_id) != len(product_ids):
        raise ValueError("One or more products are unavailable.")

    order_items = []
    subtotal = Decimal("0.00")

    for product_id, quantity in requested_quantities.items():
        product = products_by_id[product_id]
        inventory = inventories_by_product.get(product_id)

        if inventory is None:
            raise ValueError("Inventory record missing for one or more products.")

        if inventory.quantity < quantity:
            raise ValueError(
                f"Insufficient stock for product: {product.name}."
            )

        if product.price is None or product.price < 0:
            raise ValueError(
                f"Invalid price for product: {product.name}."
            )

        unit_price = _to_decimal(
            product.price,
            "Product price"
        )

        line_total = (unit_price * quantity).quantize(
            Decimal("0.01")
        )

        subtotal += line_total

        order_items.append(
            ShopOrderItem(
                product_id=product.id,
                product_name=product.name,
                product_sku=product.sku,
                quantity=quantity,
                unit_price=unit_price,
                line_total=line_total
            )
        )

    subtotal = subtotal.quantize(Decimal("0.01"))
    total_amount = (subtotal + delivery_charge).quantize(
        Decimal("0.01")
    )

    order = ShopOrder(
        order_number=_generate_order_number(),
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=customer_email or None,
        delivery_address=delivery_address,
        customer_note=customer_note or None,
        subtotal=subtotal,
        delivery_charge=delivery_charge,
        total_amount=total_amount,
        items=order_items,
        delivery_latitude=delivery_latitude,
        delivery_longitude=delivery_longitude,
        road_distance_km=road_distance_km,
        estimated_duration_seconds=estimated_duration_seconds,
        routing_provider=routing_provider,
    )

    db.session.add(order)

    if commit:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
    else:
        db.session.flush()

    return order
