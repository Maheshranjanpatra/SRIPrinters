import uuid
from datetime import datetime, timezone
from app.models import db


def _generate_print_code() -> str:
    return f"PRT-{uuid.uuid4().hex[:6].upper()}"


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class PrintOrder(db.Model):
    __tablename__ = "print_orders"

    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(
        db.String(20),
        unique=True,
        nullable=False,
        index=True,
        default=_generate_print_code,
    )

    # Uploaded Document Metadata
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size_bytes = db.Column(db.Integer, nullable=False)
    file_extension = db.Column(db.String(16), nullable=False)

    # Print Configuration
    total_pages = db.Column(db.Integer, nullable=False, default=1)
    selected_pages = db.Column(db.String(50), nullable=False, default="all")
    printable_page_count = db.Column(db.Integer, nullable=False, default=1)
    color_mode = db.Column(db.String(16), nullable=False, default="bw")      # bw | color
    sides = db.Column(db.String(16), nullable=False, default="single")       # single | double
    copies = db.Column(db.Integer, nullable=False, default=1)

    # Pricing & Payment
    rate_per_page = db.Column(db.Float, nullable=False, default=3.0)
    total_amount = db.Column(db.Float, nullable=False, default=3.0)
    payment_status = db.Column(db.String(24), nullable=False, default="pending")  # pending | paid | failed
    payment_reference = db.Column(db.String(120), nullable=True)

    # Optional Customer Details & Shop Workflow Status
    customer_name = db.Column(db.String(120), nullable=True)
    customer_phone = db.Column(db.String(30), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    print_status = db.Column(
        db.String(24),
        nullable=False,
        default="uploaded",
    )  # uploaded | queued | accepted | ready | completed | cancelled

    # Telegram Bot Tracking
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
            "original_filename": self.original_filename,
            "file_size_bytes": self.file_size_bytes,
            "file_extension": self.file_extension,
            "total_pages": self.total_pages,
            "selected_pages": self.selected_pages,
            "printable_page_count": self.printable_page_count,
            "color_mode": self.color_mode,
            "sides": self.sides,
            "copies": self.copies,
            "rate_per_page": self.rate_per_page,
            "total_amount": self.total_amount,
            "payment_status": self.payment_status,
            "payment_reference": self.payment_reference,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "print_status": self.print_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
