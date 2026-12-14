from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import String, DateTime, Integer, Numeric, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..extensions import db

class ShopOrderItem(db.Model):
    __tablename__ = "shop_order_items"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="ck_shop_item_quantity_positive"),
        CheckConstraint("unit_price >= 0", name="ck_shop_item_price_nonnegative"),
        CheckConstraint("line_total >= 0", name="ck_shop_item_total_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("shop_orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"), nullable=True, index=True)
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    product_sku: Mapped[str | None] = mapped_column(String(100), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    order = relationship("ShopOrder", back_populates="items")
    product = relationship("Product")

    def __repr__(self):
        return f"<ShopOrderItem {self.product_name} x{self.quantity}>"
