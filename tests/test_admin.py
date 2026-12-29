import unittest
from decimal import Decimal

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.product import Product


class StageOneTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                "ADMIN_USERNAME": "admin@example.com",
                "ADMIN_PASSWORD_HASH": generate_password_hash("test-password"),
            }
        )
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()

    def test_public_pages_load(self):
        client = self.app.test_client()
        for path in (
            "/",
            "/stationery/",
            "/stationery/cart",
            "/services/",
            "/contact/",
            "/privacy/",
            "/terms/",
        ):
            with self.subTest(path=path):
                self.assertEqual(client.get(path).status_code, 200)

    def test_removed_routes_are_not_available(self):
        client = self.app.test_client()
        for path in (
            "/print/",
            "/stationery/checkout",
            "/stationery/api/place-order",
            "/services/request",
        ):
            with self.subTest(path=path):
                self.assertEqual(client.get(path).status_code, 404)

    def test_product_has_boolean_stock(self):
        with self.app.app_context():
            category = Category(name="Notebooks", slug="notebooks")
            db.session.add(category)
            db.session.flush()
            product = Product(
                name="Test Notebook",
                slug="test-notebook",
                category_id=category.id,
                price=Decimal("125.50"),
                in_stock=True,
            )
            db.session.add(product)
            db.session.commit()
            stored = db.session.get(Product, product.id)
            self.assertTrue(stored.in_stock)

            self.assertEqual(
                self.app.test_client()
                .get("/stationery/api/products")
                .get_json()["products"][0]["available"],
                True,
            )


if __name__ == "__main__":
    unittest.main()
