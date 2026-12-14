from flask import Blueprint, render_template
from sqlalchemy import select

from app.extensions import db
from app.models.product import Product
from app.models.category import Category
from . import admin_required

products_bp = Blueprint(
    "admin_products",
    __name__,
    url_prefix="/admin/products"
)

@products_bp.get("/")
@admin_required
def list_products():
    products = db.session.scalars(
        select(Product).order_by(Product.name.asc())
    ).all()

    categories = db.session.scalars(
        select(Category).order_by(Category.sort_order.asc())
    ).all()

    return render_template(
        "admin/products.html",
        products=products,
        categories=categories
    )
