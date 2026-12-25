from flask import Blueprint, jsonify, render_template, url_for
from sqlalchemy import select

from app.extensions import db
from app.models.product import Product

shop_bp = Blueprint("shop", __name__, url_prefix="/stationery")


@shop_bp.get("/")
def stationery():
    return render_template("pages/stationery.html")


@shop_bp.get("/cart")
def cart():
    return render_template("pages/cart.html")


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
        inventory = product.inventory_record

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
                "stock": inventory.quantity if inventory is not None else 0,
                "available": product.is_in_stock,
            }
        )

    return jsonify({"success": True, "products": result})
