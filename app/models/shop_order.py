from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db

SHOP_PICKUP_LABEL = "In-store pickup at SRI Printers"


class ShopOrder(db.Model):
    __tablename__ = "shop_orders"
    __table_args__ = (
        CheckConstraint("subtotal >= 0", name="ck_shop_order_subtotal_nonnegative"),
        CheckConstraint(
            "delivery_charge >= 0", name="ck_shop_order_delivery_nonnegative"
        ),
        CheckConstraint("total_amount >= 0", name="ck_shop_order_total_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False, index=True
    )
    customer_name: Mapped[str] = mapped_column(String(150), nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    customer_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    delivery_address: Mapped[str] = mapped_column(Text, nullable=False)
    delivery_latitude: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 7), nullable=True
    )

    delivery_longitude: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 7), nullable=True
    )

    road_distance_km: Mapped[Decimal | None] = mapped_column(
        Numeric(8, 2), nullable=True
    )

    estimated_duration_seconds: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    routing_provider: Mapped[str | None] = mapped_column(String(20), nullable=True)
    customer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )
    delivery_charge: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )
    order_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending", index=True
    )
    payment_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending", index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    items = relationship(
        "ShopOrderItem", back_populates="order", cascade="all, delete-orphan"
    )
    payments = relationship("Payment", back_populates="shop_order")

    @property
    def is_store_pickup(self) -> bool:
        return self.delivery_address == SHOP_PICKUP_LABEL

    def __repr__(self):
        return f"<ShopOrder {self.order_number}>"
