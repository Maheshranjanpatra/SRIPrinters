import unittest
from decimal import Decimal
from unittest.mock import patch

from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.inventory import Inventory
from app.models.payment import Payment
from app.models.product import Product
from app.models.shop_order import ShopOrder


class CheckoutIntegrityTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            }
        )
        with self.app.app_context():
            db.create_all()
            category = Category(name="Test", slug="test")
            product = Product(
                name="Test Product",
                slug="test-product",
                category=category,
                price=Decimal("10.00"),
                is_active=True,
            )
            inventory = Inventory(
                product=product,
                quantity=2,
                reorder_level=0,
            )
            db.session.add_all([category, product, inventory])
            db.session.commit()
            self.product_id = product.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()

    def place_order(self, client, quantity=1):
        return client.post(
            "/stationery/api/place-order",
            json={
                "customer_name": "Test Customer",
                "customer_phone": "9876543210",
                "items": [{"id": self.product_id, "quantity": quantity}],
            },
        )

    def test_catalogue_returns_stock_availability(self):
        response = self.app.test_client().get("/stationery/api/products")
        self.assertEqual(response.status_code, 200)
        product = response.get_json()["products"][0]
        self.assertEqual(product["stock"], 2)
        self.assertTrue(product["available"])

    def test_stock_is_checked_before_order_creation(self):
        response = self.place_order(self.app.test_client(), quantity=3)
        self.assertEqual(response.status_code, 400)
        with self.app.app_context():
            self.assertEqual(db.session.scalar(select(ShopOrder).limit(1)), None)

    def test_payment_creation_failure_rolls_back_order(self):
        client = self.app.test_client()
        with patch(
            "app.routes.shop.create_payment",
            side_effect=RuntimeError("payment failure"),
        ):
            response = self.place_order(client)

        self.assertEqual(response.status_code, 503)
        with self.app.app_context():
            self.assertEqual(db.session.scalar(select(ShopOrder).limit(1)), None)
            self.assertEqual(db.session.scalar(select(Payment).limit(1)), None)

    def test_successful_demo_payment_deducts_stock_once(self):
        client = self.app.test_client()
        response = self.place_order(client)
        self.assertEqual(response.status_code, 200)
        payment_number = response.get_json()["payment_number"]

        complete = client.post(
            f"/demo-payment/gateway/{payment_number}/complete/success"
        )
        self.assertEqual(complete.status_code, 302)

        with self.app.app_context():
            inventory = db.session.scalar(
                select(Inventory).where(Inventory.product_id == self.product_id)
            )
            self.assertEqual(inventory.quantity, 1)

        duplicate = client.post(
            f"/demo-payment/gateway/{payment_number}/complete/success"
        )
        self.assertEqual(duplicate.status_code, 409)

        with self.app.app_context():
            inventory = db.session.scalar(
                select(Inventory).where(Inventory.product_id == self.product_id)
            )
            self.assertEqual(inventory.quantity, 1)

    def test_payment_status_requires_session_ownership(self):
        client = self.app.test_client()
        response = self.place_order(client)
        payment_number = response.get_json()["payment_number"]

        unauthorized = self.app.test_client().get(
            f"/payment/status/{payment_number}"
        )
        self.assertEqual(unauthorized.status_code, 404)

        owned = client.get(f"/payment/status/{payment_number}")
        self.assertEqual(owned.status_code, 200)


if __name__ == "__main__":
    unittest.main()
