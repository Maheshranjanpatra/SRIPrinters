import re
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user
from sqlalchemy import select

from app.extensions import db
from app.models.product import Product
from app.models.category import Category
from app.models.inventory import Inventory
from . import admin_required
from app.services.admin import audit_action
from app.services.inventory import adjust_stock
from app.utils.images import save_image, delete_image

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
        categories=categories,
        active_page="products",
    )


def slugify(value):
    value = re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-")
    return value or "product"


def parse_money(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Enter a valid price.")
    if not amount.is_finite() or amount < 0:
        raise ValueError("Enter a valid price.")
    return amount.quantize(Decimal("0.01"))


def save_product_image(file):
    destination = save_image(
        file,
        current_app.config["PRODUCT_IMAGES_FOLDER"]
    )
    return f"/product-images/{destination.name}" if destination else None


def delete_product_image(image_path):
    delete_image(
        current_app.config["PRODUCT_IMAGES_FOLDER"],
        image_path
    )


@products_bp.route("/save", methods=["POST"])
@admin_required
def save_product():
    product_id = request.form.get("product_id")
    new_image_path = None
    old_image_path = None
    try:
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        category_id = int(request.form.get("category_id", "0"))
        price = parse_money(request.form.get("price", ""))
        original_price = parse_money(request.form.get("original_price")) if request.form.get("original_price") else None
        stock = int(request.form.get("stock", "0"))
        reorder_level = int(request.form.get("reorder_level", "5"))
        sku = request.form.get("sku", "").strip() or None

        if not name or len(name) > 200:
            raise ValueError("Enter a valid product name.")
        if stock < 0 or reorder_level < 0:
            raise ValueError("Stock quantities cannot be negative.")

        category = db.session.get(Category, category_id)
        if category is None:
            raise ValueError("Select a valid category.")

        product = db.session.get(Product, int(product_id)) if product_id else None
        if product is None:
            product = Product(
                name=name,
                description=description or None,
                category_id=category.id,
                price=price,
                original_price=original_price,
                sku=sku,
                is_active=request.form.get("is_active") == "on",
                is_featured=request.form.get("is_featured") == "on",
            )
            db.session.add(product)
        else:
            old_image_path = product.image_path
            if product.slug == slugify(product.name) and slugify(name) != product.slug:
                product.slug = slugify(name)
            product.name = name
            product.description = description or None
            product.category_id = category.id
            product.price = price
            product.original_price = original_price
            product.sku = sku
            product.is_active = request.form.get("is_active") == "on"
            product.is_featured = request.form.get("is_featured") == "on"

        base_slug = slugify(name)
        slug = base_slug
        suffix = 2
        with db.session.no_autoflush:
            while db.session.scalar(select(Product).where(Product.slug == slug, Product.id != product.id)):
                slug = f"{base_slug}-{suffix}"
                suffix += 1
        product.slug = slug

        new_image_path = save_product_image(request.files.get("image"))
        if new_image_path:
            product.image_path = new_image_path

        db.session.flush()
        inventory = product.inventory_record
        if inventory is None:
            inventory = Inventory(
                product_id=product.id,
                quantity=0,
                reorder_level=reorder_level,
            )
            db.session.add(inventory)
            db.session.flush()
            if stock:
                adjust_stock(
                    product.id,
                    stock,
                    movement_type="adjustment",
                    note="Initial stock recorded by administrator.",
                    commit=False,
                )
        else:
            quantity_change = stock - inventory.quantity
            if quantity_change:
                adjust_stock(
                    product.id,
                    quantity_change,
                    movement_type="adjustment",
                    note="Stock adjusted by administrator.",
                    commit=False,
                )
            inventory.reorder_level = reorder_level

        audit_action(
            "updated" if product_id else "created",
            "product",
            product.id,
            f"Product {product.name}",
            getattr(current_user, "id", None),
        )
        db.session.commit()
        if old_image_path and old_image_path != new_image_path:
            referenced = db.session.scalar(
                select(Product).where(Product.image_path == old_image_path)
            )
            if referenced is None:
                delete_product_image(old_image_path)
        flash("Product saved successfully.", "success")
    except (ValueError, InvalidOperation) as exc:
        db.session.rollback()
        if new_image_path:
            delete_product_image(new_image_path)
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        if new_image_path:
            delete_product_image(new_image_path)
        current_app.logger.exception("Admin product save failed")
        flash("Unable to save the product.", "error")
    return redirect(url_for("admin_products.list_products"))


@products_bp.post("/categories/save")
@admin_required
def save_category():
    try:
        category_id = request.form.get("category_id")
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        sort_order = int(request.form.get("sort_order", "0"))
        if not name or len(name) > 120:
            raise ValueError("Enter a valid category name.")
        category = db.session.get(Category, int(category_id)) if category_id else None
        if category is None:
            category = Category(name=name, slug=slugify(name))
            db.session.add(category)
        category.name = name
        category.description = description or None
        category.sort_order = sort_order
        category.is_active = request.form.get("is_active") == "on"
        base_slug = slugify(name)
        slug = base_slug
        suffix = 2
        with db.session.no_autoflush:
            while db.session.scalar(select(Category).where(Category.slug == slug, Category.id != category.id)):
                slug = f"{base_slug}-{suffix}"
                suffix += 1
        category.slug = slug
        audit_action("category_saved", "category", category.id, name, getattr(current_user, "id", None))
        db.session.commit()
        flash("Category saved.", "success")
    except (ValueError, InvalidOperation) as exc:
        db.session.rollback()
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin category save failed")
        flash("Unable to save category.", "error")
    return redirect(url_for("admin_products.list_products"))


@products_bp.post("/<int:product_id>/delete")
@admin_required
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        flash("Product not found.", "error")
        return redirect(url_for("admin_products.list_products"))
    product.is_active = False
    audit_action("archived", "product", product.id, f"Product {product.name}", getattr(current_user, "id", None))
    db.session.commit()
    flash("Product archived instead of permanently deleted.", "success")
    return redirect(url_for("admin_products.list_products"))
