from flask import Blueprint, jsonify, render_template, url_for
from sqlalchemy import select

from app.extensions import db
from app.models.category import Category
from app.models.product import Product
from app.utils.images import media_url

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
        .join(Category)
        .where(
            Product.is_active.is_(True),
            Category.is_active.is_(True),
        )
        .order_by(Product.name.asc())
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
                    media_url(
                        product.image_path
                        or url_for(
                            "static",
                            filename=f"images/items/{product.slug}.webp",
                        )
                    )
                ),
                "available": product.in_stock,
                "is_featured": product.is_featured,
            }
        )

    return jsonify({"success": True, "products": result})
