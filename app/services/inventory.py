
from sqlalchemy import select

from app.extensions import db
from app.models.inventory import Inventory, InventoryMovement
from app.models.shop_order import ShopOrder


VALID_MOVEMENT_TYPES = {
    "purchase",
    "sale",
    "adjustment",
    "return",
    "damage",
    "correction"
}


def get_inventory(product_id):
    if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id < 1:
        raise ValueError("Invalid product ID.")

    inventory = db.session.scalar(
        select(Inventory).where(
            Inventory.product_id == product_id
        )
    )

    if inventory is None:
        raise ValueError("Inventory record not found.")

    return inventory


def get_low_stock_items():
    return db.session.scalars(
        select(Inventory)
        .where(Inventory.quantity <= Inventory.reorder_level)
        .order_by(Inventory.quantity.asc())
    ).all()


def get_stock_quantity(product_id):
    return get_inventory(product_id).quantity


def adjust_stock(
    product_id,
    quantity_change,
    movement_type="adjustment",
    reference=None,
    note=None,
    commit=True
):
    if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id < 1:
        raise ValueError("Invalid product ID.")

    if isinstance(quantity_change, bool) or not isinstance(quantity_change, int):
        raise ValueError("Stock change must be an integer.")

    if quantity_change == 0:
        raise ValueError("Stock change cannot be zero.")

    movement_type = str(movement_type).strip().lower()

    if movement_type not in VALID_MOVEMENT_TYPES:
        raise ValueError("Invalid inventory movement type.")

    if reference is not None:
        reference = str(reference).strip()
        if len(reference) > 120:
            raise ValueError("Reference is too long.")

    if note is not None:
        note = str(note).strip()
        if len(note) > 2000:
            raise ValueError("Inventory note is too long.")

    inventory = db.session.scalar(
        select(Inventory)
        .where(Inventory.product_id == product_id)
        .with_for_update()
    )

    if inventory is None:
        raise ValueError("Inventory record not found.")

    previous_quantity = inventory.quantity
    new_quantity = previous_quantity + quantity_change

    if new_quantity < 0:
        raise ValueError("Insufficient stock.")

    movement = InventoryMovement(
        inventory=inventory,
        movement_type=movement_type,
        quantity_change=quantity_change,
        previous_quantity=previous_quantity,
        new_quantity=new_quantity,
        reference=reference or None,
        note=note or None
    )

    inventory.quantity = new_quantity

    try:
        db.session.add(movement)
        if commit:
            db.session.commit()
        else:
            db.session.flush()
        return inventory
    except Exception:
        db.session.rollback()
        raise


def add_stock(
    product_id,
    quantity,
    reference=None,
    note=None
):
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        raise ValueError("Restock quantity must be a positive integer.")

    return adjust_stock(
        product_id=product_id,
        quantity_change=quantity,
        movement_type="purchase",
        reference=reference,
        note=note
    )


def remove_stock(
    product_id,
    quantity,
    reference=None,
    note=None
):
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        raise ValueError("Removal quantity must be a positive integer.")

    return adjust_stock(
        product_id=product_id,
        quantity_change=-quantity,
        movement_type="adjustment",
        reference=reference,
        note=note
    )


def deduct_stock_for_order(order_id, commit=True):
    if isinstance(order_id, bool) or not isinstance(order_id, int) or order_id < 1:
        raise ValueError("Invalid order ID.")

    order = db.session.scalar(
        select(ShopOrder)
        .where(ShopOrder.id == order_id)
        .with_for_update()
    )

    if order is None:
        raise ValueError("Shop order not found.")

    if not order.items:
        raise ValueError("Cannot deduct stock for an empty order.")

    reference = order.order_number

    product_quantities = {}

    for item in order.items:
        if item.product_id is None:
            raise ValueError(
                f"Product '{item.product_name}' is no longer available."
            )

        product_quantities[item.product_id] = (
            product_quantities.get(item.product_id, 0) + item.quantity
        )

    product_ids = sorted(product_quantities)

    inventories = db.session.scalars(
        select(Inventory)
        .where(Inventory.product_id.in_(product_ids))
        .order_by(Inventory.product_id.asc())
        .with_for_update()
    ).all()

    inventory_by_product = {
        inventory.product_id: inventory
        for inventory in inventories
    }

    if len(inventory_by_product) != len(product_ids):
        raise ValueError("Inventory record missing for one or more products.")

    existing_movements = db.session.scalars(
        select(InventoryMovement)
        .where(
            InventoryMovement.reference == reference,
            InventoryMovement.movement_type == "sale"
        )
    ).all()

    if existing_movements:
        return existing_movements

    movements = []

    for product_id, quantity in product_quantities.items():
        inventory = inventory_by_product[product_id]

        if inventory.quantity < quantity:
            raise ValueError(
                f"Insufficient stock for product ID {product_id}."
            )

        previous_quantity = inventory.quantity
        new_quantity = previous_quantity - quantity

        inventory.quantity = new_quantity

        movements.append(
            InventoryMovement(
                inventory=inventory,
                movement_type="sale",
                quantity_change=-quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reference=reference,
                note="Stock deducted for shop order."
            )
        )

    try:
        db.session.add_all(movements)
        if commit:
            db.session.commit()
        else:
            db.session.flush()
        return movements
    except Exception:
        db.session.rollback()
        raise


def restore_stock_for_order(order_id, commit=True):
    if isinstance(order_id, bool) or not isinstance(order_id, int) or order_id < 1:
        raise ValueError("Invalid order ID.")

    order = db.session.scalar(
        select(ShopOrder)
        .where(ShopOrder.id == order_id)
        .with_for_update()
    )

    if order is None:
        raise ValueError("Shop order not found.")

    reference = order.order_number
    existing_sale = db.session.scalar(
        select(InventoryMovement.id)
        .where(
            InventoryMovement.reference == reference,
            InventoryMovement.movement_type == "sale",
        )
        .limit(1)
    )

    if existing_sale is None:
        raise ValueError("Stock was not deducted for this order.")

    existing_return = db.session.scalars(
        select(InventoryMovement)
        .where(
            InventoryMovement.reference == reference,
            InventoryMovement.movement_type == "return",
        )
    ).all()

    if existing_return:
        return existing_return

    product_quantities = {}

    for item in order.items:
        if item.product_id is None:
            raise ValueError("A product is no longer available.")
        product_quantities[item.product_id] = (
            product_quantities.get(item.product_id, 0) + item.quantity
        )

    inventories = db.session.scalars(
        select(Inventory)
        .where(Inventory.product_id.in_(product_quantities))
        .order_by(Inventory.product_id.asc())
        .with_for_update()
    ).all()

    inventory_by_product = {
        inventory.product_id: inventory
        for inventory in inventories
    }

    movements = []

    for product_id, quantity in product_quantities.items():
        inventory = inventory_by_product.get(product_id)
        if inventory is None:
            raise ValueError("Inventory record missing for one or more products.")

        previous_quantity = inventory.quantity
        new_quantity = previous_quantity + quantity
        inventory.quantity = new_quantity
        movements.append(
            InventoryMovement(
                inventory=inventory,
                movement_type="return",
                quantity_change=quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reference=reference,
                note="Stock restored for refunded shop order.",
            )
        )

    db.session.add_all(movements)
    if commit:
        db.session.commit()
    else:
        db.session.flush()
    return movements


def restock_returned_items(
    product_id,
    quantity,
    reference=None,
    note=None
):
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        raise ValueError("Return quantity must be a positive integer.")

    return adjust_stock(
        product_id=product_id,
        quantity_change=quantity,
        movement_type="return",
        reference=reference,
        note=note or "Returned items added back to inventory."
    )
