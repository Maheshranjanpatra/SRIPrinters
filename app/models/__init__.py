from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from app.models.print_order import PrintOrder  # noqa: E402, F401
from app.models.product import Product, ShopOrder  # noqa: E402, F401
from app.models.inquiry import ContactInquiry  # noqa: E402, F401

__all__ = ["db", "PrintOrder", "Product", "ShopOrder", "ContactInquiry"]
