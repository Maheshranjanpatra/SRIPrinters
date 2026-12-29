from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from sqlalchemy import select

from app.extensions import db
from app.models.business import Banner
from app.utils.images import delete_image, save_image

from . import admin_required

admin_banners_bp = Blueprint(
    "admin_banners",
    __name__,
    url_prefix="/admin/banners",
)


@admin_banners_bp.get("/", strict_slashes=False)
@admin_required
def list_banners():
    banners = db.session.scalars(
        select(Banner).order_by(Banner.sort_order.asc(), Banner.id.asc())
    ).all()
    return render_template(
        "admin/banners.html",
        banners=banners,
        active_page="banners",
    )


@admin_banners_bp.post("/save")
@admin_required
def save_banner():
    banner_id = request.form.get("banner_id", "").strip()
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    link_url = request.form.get("link_url", "").strip()

    try:
        sort_order = int(request.form.get("sort_order", "0"))
        if sort_order < 0:
            raise ValueError("Sort order cannot be negative.")

        banner = db.session.get(Banner, int(banner_id)) if banner_id else None
        if banner_id and banner is None:
            raise ValueError("The banner no longer exists.")

        old_image = banner.image_url if banner else None
        new_image = save_image(
            request.files.get("image"),
            current_app.config["PRODUCT_IMAGES_FOLDER"],
        )
        if not banner and not new_image:
            raise ValueError("Select an image for the banner.")

        if banner is None:
            banner = Banner(image_url=f"/product-images/{new_image.name}")
            db.session.add(banner)
        elif new_image:
            banner.image_url = f"/product-images/{new_image.name}"

        banner.title = title or None
        banner.description = description or None
        banner.link_url = link_url or None
        banner.sort_order = sort_order
        banner.is_active = request.form.get("is_active") == "on"
        db.session.commit()

        if old_image and new_image and old_image != new_image:
            delete_image(current_app.config["PRODUCT_IMAGES_FOLDER"], old_image)
        flash("Banner saved successfully.", "success")
    except (ValueError, TypeError) as exc:
        db.session.rollback()
        flash(str(exc), "error")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin banner save failed")
        flash("Unable to save the banner.", "error")
    return redirect(url_for("admin_banners.list_banners"))


@admin_banners_bp.post("/<int:banner_id>/delete")
@admin_required
def delete_banner(banner_id):
    banner = db.session.get(Banner, banner_id)
    if banner is None:
        flash("Banner not found.", "error")
        return redirect(url_for("admin_banners.list_banners"))

    image_url = banner.image_url
    db.session.delete(banner)
    db.session.commit()
    delete_image(current_app.config["PRODUCT_IMAGES_FOLDER"], image_url)
    flash("Banner deleted.", "success")
    return redirect(url_for("admin_banners.list_banners"))
