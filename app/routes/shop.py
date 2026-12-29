
from flask import Blueprint, jsonify, render_template, url_for
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.extensions import db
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
        .options(joinedload(Product.category))
        .where(Product.is_active.is_(True))
        .order_by(Product.name.asc())
    ).unique().all()

    result = []

    for product in products:
        category = product.category

        image_path = (
            product.image_path
            or url_for(
                "static",
                filename=f"images/items/{product.slug}.webp",
            )
        )

        result.append({
            "id": product.id,
            "title": product.name,
            "description": product.description or "",
            "price": float(product.price),
            "category": category.slug if category else "other",
            "categoryLabel": category.name if category else "OTHER",
            "icon": "document",
            "image_url": media_url(image_path),
            "available": product.in_stock,
            "is_featured": product.is_featured,
        })

    response = jsonify({
        "success": True,
        "products": result,
    })

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, max-age=0"
    )

    return response
