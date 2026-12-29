
import re
from decimal import Decimal

from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.models.business import Banner
from app.models.category import Category
from app.models.product import Product

app = create_app()

CATEGORIES = [
    ("notebooks", "Notebooks & Registers", "Notebooks and registers.", 1),
    ("writing", "Writing Supplies", "Pens, pencils and writing accessories.", 2),
    ("paper", "Paper Products", "Paper and chart products.", 3),
    ("files", "Files & Folders", "Document files and folders.", 4),
    ("art", "Art & Geometry", "Art and geometry stationery.", 5),
    ("office", "Office Supplies", "Everyday office stationery.", 6),
]

PRODUCTS = [
    ("notebooks", "Long Notebook", "200-page long notebook.", 65),
    ("notebooks", "Short Notebook", "Single-line short notebook.", 35),
    ("notebooks", "Practical Notebook", "Notebook for practical work.", 55),
    ("notebooks", "Class Register", "Large ruled register.", 110),
    ("writing", "Blue Ball Pen", "Smooth blue ball pen.", 10),
    ("writing", "Black Ball Pen", "Smooth black ball pen.", 10),
    ("writing", "Gel Pen", "Fine-tip gel pen.", 20),
    ("writing", "Pencil", "HB writing pencil.", 5),
    ("writing", "Eraser", "Soft dust-free eraser.", 5),
    ("writing", "Sharpener", "Single-hole pencil sharpener.", 5),
    ("paper", "A4 Paper Pack", "Pack of 100 A4 sheets.", 90),
    ("paper", "Ruled Sheets", "Pack of 20 ruled sheets.", 20),
    ("paper", "Graph Sheets", "Pack of 10 graph sheets.", 15),
    ("paper", "Chart Paper", "Single large chart paper.", 10),
    ("files", "Document File", "Everyday document file.", 25),
    ("files", "Button File", "Transparent button folder.", 20),
    ("files", "Transparent Folder", "Clear document folder.", 15),
    ("files", "Clipboard", "Writing clipboard with clip.", 65),
    ("art", "Geometry Box", "Basic geometry instrument set.", 85),
    ("art", "30 cm Ruler", "Transparent 30 cm ruler.", 10),
    ("art", "Compass", "Geometry compass.", 25),
    ("art", "Protractor", "180-degree protractor.", 10),
    ("art", "Colour Pencils", "Set of 12 colour pencils.", 60),
    ("office", "Mini Stapler", "Compact desktop stapler.", 55),
    ("office", "Staple Pins", "Standard staple pin box.", 15),
    ("office", "Glue Stick", "Small stationery glue stick.", 25),
    ("office", "Scissors", "General-purpose scissors.", 35),
]

BANNERS = [
    ("PAN Card", "Application, correction and reprint assistance.", "ad1.webp"),
    ("PVC Card", "Durable PVC card printing.", "ad2.webp"),
    ("Driving Licence", "Application and renewal assistance.", "ad3.webp"),
    ("Insurance", "Policy assistance and online support.", "ad4.webp"),
    ("Money Transfer", "Convenient money transfer assistance.", "ad5.webp"),
    ("Voter Card", "Application and correction assistance.", "ad6.webp"),
    ("Scholarship Application", "Online application and document assistance.", "ad7.webp"),
]


def slugify(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-")


def seed_catalogue():
    added_categories = 0
    added_products = 0
    added_banners = 0

    try:
        categories = {}

        for slug, name, description, order in CATEGORIES:
            category = db.session.scalar(
                select(Category).where(Category.slug == slug)
            )

            if category is None:
                category = Category(
                    name=name,
                    slug=slug,
                    description=description,
                    sort_order=order,
                    is_active=True,
                )
                db.session.add(category)
                added_categories += 1

            categories[slug] = category

        db.session.flush()

        for category_slug, name, description, price in PRODUCTS:
            slug = slugify(name)

            existing = db.session.scalar(
                select(Product).where(Product.slug == slug)
            )

            if existing is not None:
                continue

            db.session.add(
                Product(
                    sku=f"DEMO-ST-{slug.upper()}",
                    name=name,
                    slug=slug,
                    description=description,
                    category_id=categories[category_slug].id,
                    price=Decimal(str(price)),
                    original_price=None,
                    image_path=f"/static/images/items/{slug}.webp",
                    is_featured=False,
                    is_active=True,
                    in_stock=True,
                )
            )
            added_products += 1

        for order, (title, description, filename) in enumerate(BANNERS):
            image_path = f"/static/images/ads/{filename}"

            existing = db.session.scalar(
                select(Banner)
                .where(
                    (Banner.image_url == image_path)
                    | (Banner.title == title)
                )
                .order_by(Banner.id.asc())
            )

            if existing is not None:
                continue

            db.session.add(
                Banner(
                    image_url=image_path,
                    title=title,
                    description=description,
                    link_url="/services/",
                    sort_order=order,
                    is_active=True,
                )
            )
            added_banners += 1

        db.session.commit()

        print("\nCATALOGUE SUCCESSFULLY STORED IN DATABASE")
        print("New categories:", added_categories)
        print("New products:", added_products)
        print("New banners:", added_banners)
        print("Total catalogue products:", len(PRODUCTS))
        print("Total homepage banners:", len(BANNERS))

    except Exception:
        db.session.rollback()
        raise


if __name__ == "__main__":
    with app.app_context():
        seed_catalogue()
