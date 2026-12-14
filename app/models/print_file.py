from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, BigInteger, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..extensions import db

class PrintFile(db.Model):
    __tablename__ = "print_files"
    __table_args__ = (
        CheckConstraint("file_size >= 0", name="ck_print_file_size_nonnegative"),
        CheckConstraint("page_count >= 0", name="ck_print_file_page_count_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("print_orders.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    storage_path: Mapped[str] = mapped_column(String(700), nullable=False)
    file_extension: Mapped[str] = mapped_column(String(15), nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    processing_status: Mapped[str] = mapped_column(String(30), nullable=False, default="uploaded")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    order = relationship("PrintOrder", back_populates="files")

    def __repr__(self):
        return f"<PrintFile {self.original_filename}>"
