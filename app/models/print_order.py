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


class PrintOrder(db.Model):
    __tablename__ = "print_orders"
    __table_args__ = (
        CheckConstraint("copies >= 1", name="ck_print_order_copies_positive"),
        CheckConstraint(
            "page_count >= 0", name="ck_print_order_page_count_nonnegative"
        ),
        CheckConstraint("total_amount >= 0", name="ck_print_order_total_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False, index=True
    )
    customer_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    customer_phone: Mapped[str | None] = mapped_column(
        String(20), nullable=True, index=True
    )
    customer_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    print_type: Mapped[str] = mapped_column(String(30), nullable=False, default="bw")
    sides: Mapped[str] = mapped_column(String(20), nullable=False, default="single")
    paper_size: Mapped[str] = mapped_column(String(20), nullable=False, default="A4")
    copies: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    page_selection: Mapped[str] = mapped_column(
        String(20), nullable=False, default="all"
    )
    page_range_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_range_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    subtotal: Mapped[Decimal] = mapped_column(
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

    files = relationship(
        "PrintFile",
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="PrintFile.created_at.asc()",
    )

    def __repr__(self):
        return f"<PrintOrder {self.order_number}>"
