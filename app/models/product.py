import uuid
from datetime import datetime, timezone
from app.models import db


def _generate_shop_code() -> str:
    return f"SHP-{uuid.uuid4().hex[:6].upper()}"


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(64), unique=True, nullable=False, index=True)
    category = db.Column(db.String(40), nullable=False, index=True)
    category_label = db.Column(db.String(64), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    icon = db.Column(db.String(40), nullable=False, default="document")
    stock_qty = db.Column(db.Integer, nullable=False, default=50)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.sku,
            "db_id": self.id,
            "category": self.category,
            "categoryLabel": self.category_label,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "icon": self.icon,
            "stock_qty": self.stock_qty,
            "in_stock": self.stock_qty > 0,
        }


class ShopOrder(db.Model):
    __tablename__ = "shop_orders"

    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(
        db.String(20),
        unique=True,
        nullable=False,
        index=True,
        default=_generate_shop_code,
    )
    customer_name = db.Column(db.String(120), nullable=True)
    customer_phone = db.Column(db.String(30), nullable=True)
    items_json = db.Column(db.JSON, nullable=False, default=list)
    item_count = db.Column(db.Integer, nullable=False, default=0)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    order_status = db.Column(
        db.String(24),
        nullable=False,
        default="pending",
    )  # pending | accepted | ready | completed | cancelled
    telegram_message_id = db.Column(db.Integer, nullable=True)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        onupdate=_utcnow,
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_code": self.order_code,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "items": self.items_json,
            "item_count": self.item_count,
            "total_amount": self.total_amount,
            "order_status": self.order_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def seed_default_products() -> None:
    """Populate the SQLite products table with the default stationery catalog if empty."""
    if Product.query.first() is not None:
        return

    default_items = [
        Product(
            sku="prod-a4-ream",
            category="paper",
            category_label="PAPER",
            title="75 GSM A4 Copier Paper Ream",
            description="500 bright white jam-free sheets engineered for crisp double-sided laser and inkjet printing.",
            price=310.0,
            icon="document",
            stock_qty=40,
        ),
        Product(
            sku="prod-gel-pack",
            category="pens",
            category_label="PENS & PENCILS",
            title="Precision 0.5mm Gel Pen Set",
            description="Pack of 5 waterproof archival blue and black needle-tip pens with cushioned grip.",
            price=85.0,
            icon="pen",
            stock_qty=75,
        ),
        Product(
            sku="prod-ring-binder",
            category="files",
            category_label="FILES & FOLDERS",
            title="A4 Frosted Poly Ring Binder",
            description="Durable matte translucent 2-D ring folder with spine label slot for project reports.",
            price=120.0,
            icon="folder",
            stock_qty=60,
        ),
        Product(
            sku="prod-sticky-notes",
            category="desk",
            category_label="DESK ESSENTIALS",
            title="Pastel Index Tab & Note Cube",
            description="400 repositionable smooth-writing sheets and page markers for quick textbook indexing.",
            price=75.0,
            icon="desk",
            stock_qty=90,
        ),
        Product(
            sku="prod-spiral-pad",
            category="paper",
            category_label="PAPER",
            title="Golden Ratio Ruled Spiral Notebook",
            description="180 perforated 80 GSM cream-white pages with lay-flat twin-wire binding and hard cover.",
            price=140.0,
            icon="document",
            stock_qty=55,
        ),
        Product(
            sku="prod-mech-pencil",
            category="pens",
            category_label="PENS & PENCILS",
            title="Drafting Mechanical Pencil 0.7mm",
            description="Balanced knurled metal barrel with HB polymer lead refills and built-in precision eraser.",
            price=95.0,
            icon="pen",
            stock_qty=65,
        ),
        Product(
            sku="prod-expanding-file",
            category="files",
            category_label="FILES & FOLDERS",
            title="12-Pocket Expanding Document File",
            description="Accordion organizer with colour-coded tabs and elastic closure for certificates and bills.",
            price=195.0,
            icon="folder",
            stock_qty=35,
        ),
        Product(
            sku="prod-desk-organizer",
            category="desk",
            category_label="DESK ESSENTIALS",
            title="Compact Steel Stapler & Pin Kit",
            description="All-metal smooth-action desktop stapler bundled with 1,000 rust-resistant No. 10 staples.",
            price=160.0,
            icon="desk",
            stock_qty=45,
        ),
    ]

    db.session.add_all(default_items)
    db.session.commit()
