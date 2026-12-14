
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Text,
    DateTime,
    Integer,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db


class Inventory(db.Model):
    __tablename__ = "inventory"
    __table_args__ = (
        CheckConstraint(
            "quantity >= 0",
            name="ck_inventory_quantity_nonnegative"
        ),
        CheckConstraint(
            "reorder_level >= 0",
            name="ck_inventory_reorder_level_nonnegative"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )
    reorder_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=5
    )
    unit: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        default="piece"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    product = relationship("Product", back_populates="inventory_record")
    movements = relationship(
        "InventoryMovement",
        back_populates="inventory",
        cascade="all, delete-orphan",
        order_by="InventoryMovement.created_at.desc()"
    )

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level

    def __repr__(self):
        return (
            f"<Inventory product_id={self.product_id} "
            f"quantity={self.quantity}>"
        )


class InventoryMovement(db.Model):
    __tablename__ = "inventory_movements"
    __table_args__ = (
        CheckConstraint(
            "quantity_change != 0",
            name="ck_inventory_movement_nonzero"
        ),
        CheckConstraint(
            "previous_quantity >= 0",
            name="ck_inventory_previous_nonnegative"
        ),
        CheckConstraint(
            "new_quantity >= 0",
            name="ck_inventory_new_nonnegative"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    inventory_id: Mapped[int] = mapped_column(
        ForeignKey("inventory.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    movement_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )
    quantity_change: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    previous_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    new_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    reference: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    inventory = relationship("Inventory", back_populates="movements")

    def __repr__(self):
        return (
            f"<InventoryMovement {self.movement_type} "
            f"{self.quantity_change}>"
        )
