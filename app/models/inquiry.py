import uuid
from datetime import datetime, timezone
from app.models import db


def _generate_inquiry_code() -> str:
    return f"INQ-{uuid.uuid4().hex[:6].upper()}"


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ContactInquiry(db.Model):
    __tablename__ = "contact_inquiries"

    id = db.Column(db.Integer, primary_key=True)
    inquiry_code = db.Column(
        db.String(20),
        unique=True,
        nullable=False,
        index=True,
        default=_generate_inquiry_code,
    )
    inquiry_type = db.Column(
        db.String(40),
        nullable=False,
        default="Other Inquiry",
    )  # Bulk Order | Complaint | Other Inquiry
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(30), nullable=True)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(24),
        nullable=False,
        default="new",
    )  # new | in_progress | resolved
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
            "inquiry_code": self.inquiry_code,
            "inquiry_type": self.inquiry_type,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "message": self.message,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
