
from decimal import Decimal

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.product import Product
from app.models.inventory import Inventory


app = create_app()

DEMO_STOCK = 20

CATALOGUE = {
    "notebooks": {
        "name": "Notebooks & Registers",
        "products": [
            ("Long Notebook", "200-page long notebook.", 65),
            ("Short Notebook", "Single-line short notebook.", 35),
            ("Practical Notebook", "Notebook for practical work.", 55),
            ("Class Register", "Large ruled register.", 110),
        ],
    },
    "writing": {
        "name": "Writing Supplies",
        "products": [
            ("Blue Ball Pen", "Smooth blue ball pen.", 10),
            ("Black Ball Pen", "Smooth black ball pen.", 10),
            ("Gel Pen", "Fine-tip gel pen.", 20),
            ("Pencil", "HB writing pencil.", 5),
            ("Eraser", "Soft dust-free eraser.", 5),
            ("Sharpener", "Single-hole pencil sharpener.", 5),
        ],
    },
    "paper": {
        "name": "Paper Products",
        "products": [
            ("A4 Paper Pack", "Pack of 100 A4 sheets.", 90),
            ("Ruled Sheets", "Pack of 20 ruled sheets.", 20),
            ("Graph Sheets", "Pack of 10 graph sheets.", 15),
            ("Chart Paper", "Single large chart paper.", 10),
        ],
    },
    "files": {
        "name": "Files & Folders",
        "products": [
            ("Document File", "Everyday document file.", 25),
            ("Button File", "Transparent button folder.", 20),
            ("Transparent Folder", "Clear document folder.", 15),
            ("Clipboard", "Writing clipboard with clip.", 65),
        ],
    },
    "art": {
        "name": "Art & Geometry",
        "products": [
            ("Geometry Box", "Basic geometry instrument set.", 85),
            ("30 cm Ruler", "Transparent 30 cm ruler.", 10),
            ("Compass", "Geometry compass.", 25),
            ("Protractor", "180-degree protractor.", 10),
            ("Colour Pencils", "Set of 12 colour pencils.", 60),
        ],
    },
    "office": {
        "name": "Office Supplies",
        "products": [
            ("Mini Stapler", "Compact desktop stapler.", 55),
            ("Staple Pins", "Standard staple pin box.", 15),
            ("Glue Stick", "Small stationery glue stick.", 25),
            ("Scissors", "General-purpose scissors.", 35),
        ],
    },
}


def seed():
    added_categories = 0
    added_products = 0

    try:
        for category_index, (category_slug, data) in enumerate(
            CATALOGUE.items(), start=1
        ):
            category = db.session.query(Category).filter_by(
                slug=category_slug
            ).first()

            if category is None:
                category = Category(
                    name=data["name"],
                    slug=category_slug,
                    description=f"Demo {data['name'].lower()} catalogue.",
                    sort_order=category_index,
                    is_active=True,
                )
                db.session.add(category)
                db.session.flush()
                added_categories += 1

            for product_name, description, price in data["products"]:
                slug = product_name.lower().replace(" ", "-")
                sku = f"DEMO-ST-{slug.upper().replace('-', '-')}"

                product = db.session.query(Product).filter_by(
                    slug=slug
                ).first()

                if product is not None:
                    continue

                product = Product(
                    sku=sku,
                    name=product_name,
                    slug=slug,
                    description=description,
                    category_id=category.id,
                    price=Decimal(str(price)),
                    image_path=None,
                    is_active=True,
                )

                db.session.add(product)
                db.session.flush()

                db.session.add(
                    Inventory(
                        product_id=product.id,
                        quantity=DEMO_STOCK,
                        reorder_level=5,
                        unit="piece",
                    )
                )

                added_products += 1

        db.session.commit()

        print("Demo catalogue seeded successfully.")
        print(f"New categories: {added_categories}")
        print(f"New products: {added_products}")
        print(f"Initial stock per new product: {DEMO_STOCK}")

    except Exception:
        db.session.rollback()
        raise


if __name__ == "__main__":
    with app.app_context():
        seed()
