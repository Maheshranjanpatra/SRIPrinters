import io
import tempfile
import unittest
from decimal import Decimal

from PIL import Image
from sqlalchemy import select
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.business import BusinessService, WebsiteSetting
from app.models.category import Category
from app.models.payment import Payment
from app.models.print_order import PrintOrder
from app.models.product import Product
from app.models.service_order import ServiceOrder


class AdminTestCase(unittest.TestCase):
    def setUp(self):
        self.product_directory = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                "ADMIN_USERNAME": "admin@example.com",
                "ADMIN_PASSWORD_HASH": generate_password_hash(
                    "Strong-Test-Password-123!"
                ),
                "ADMIN_LOGIN_MAX_ATTEMPTS": 2,
                "PRODUCT_IMAGES_FOLDER": self.product_directory.name,
                "TELEGRAM_ORDER_NOTIFICATIONS": False,
            }
        )
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
        self.product_directory.cleanup()

    def login(self, client):
        verify = client.post(
            "/admin/login/verify-username",
            json={"username": "admin@example.com"},
        )
        self.assertEqual(verify.status_code, 200)
        authenticate = client.post(
            "/admin/login/authenticate",
            json={
                "password": "Strong-Test-Password-123!",
                "remember": False,
            },
        )
        self.assertEqual(authenticate.status_code, 200)

    def test_public_pages_catalogue_and_disabled_routes(self):
        client = self.app.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/stationery/").status_code, 200)
        self.assertEqual(client.get("/stationery/cart").status_code, 200)
        self.assertEqual(client.get("/stationery/api/products").status_code, 200)

        for path in (
            "/print/",
            "/print/api/orders",
            "/demo-payment/gateway",
            "/stationery/checkout",
            "/stationery/api/place-order",
        ):
            with self.subTest(path=path):
                self.assertEqual(client.get(path).status_code, 404)

    def test_json_login_logout_and_legacy_post_removal(self):
        client = self.app.test_client()
        self.assertEqual(client.post("/admin/login", data={}).status_code, 405)
        self.login(client)
        self.assertEqual(client.get("/admin/").status_code, 200)
        self.assertEqual(client.post("/admin/logout").status_code, 302)
        self.assertIn(client.get("/admin/").status_code, (302, 403))

    def test_login_rate_limit_applies_to_username_verification(self):
        client = self.app.test_client()
        for _ in range(2):
            response = client.post(
                "/admin/login/verify-username",
                json={"username": "wrong@example.com"},
            )
            self.assertEqual(response.status_code, 401)

        blocked = client.post(
            "/admin/login/verify-username",
            json={"username": "wrong@example.com"},
        )
        self.assertEqual(blocked.status_code, 429)

    def test_product_creation_and_image_upload(self):
        with self.app.app_context():
            category = Category(name="Notebooks", slug="notebooks")
            db.session.add(category)
            db.session.commit()
            category_id = category.id

        client = self.app.test_client()
        self.login(client)

        image_stream = io.BytesIO()
        Image.new("RGB", (20, 20), "blue").save(image_stream, format="PNG")
        image_stream.seek(0)
        response = client.post(
            "/admin/products/save",
            data={
                "name": "Test Notebook",
                "description": "Test description",
                "category_id": str(category_id),
                "price": "125.50",
                "stock": "12",
                "reorder_level": "3",
                "is_active": "on",
                "image": (image_stream, "image.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)

        catalogue = client.get("/stationery/api/products").get_json()
        product = next(
            item for item in catalogue["products"] if item["title"] == "Test Notebook"
        )
        self.assertTrue(product["available"])
        self.assertTrue(product["image_url"].startswith("/product-images/"))

        with self.app.app_context():
            stored = db.session.scalar(
                select(Product).where(Product.name == "Test Notebook")
            )
            self.assertIsNotNone(stored)
            self.assertEqual(stored.inventory_record.quantity, 12)

    def test_service_request_and_admin_order_listing(self):
        with self.app.app_context():
            service = BusinessService(
                name="Document Assistance",
                slug="document-assistance",
                is_active=True,
            )
            db.session.add(service)
            db.session.commit()
            service_id = service.id

        client = self.app.test_client()
        response = client.post(
            "/services/request",
            data={
                "service_id": str(service_id),
                "customer_name": "Service Customer",
                "customer_phone": "9876543210",
                "customer_email": "service@example.com",
                "request_details": "Please prepare my application.",
            },
        )
        self.assertEqual(response.status_code, 302)

        with self.app.app_context():
            order = db.session.scalar(
                select(ServiceOrder).where(
                    ServiceOrder.customer_name == "Service Customer"
                )
            )
            self.assertIsNotNone(order)
            self.assertEqual(order.payment_status, "not_required")
            order_id = order.id

        invalid = client.post(
            "/services/request",
            data={
                "service_id": str(service_id),
                "customer_name": "",
                "customer_phone": "bad",
                "request_details": "",
            },
        )
        self.assertEqual(invalid.status_code, 302)

        self.login(client)
        orders = client.get("/admin/orders?type=service")
        self.assertEqual(orders.status_code, 200)
        self.assertIn(b"Service Customer", orders.data)
        detail = client.get(f"/admin/orders/service/{order_id}")
        self.assertEqual(detail.status_code, 200)
        self.assertIn(b"Please prepare my application.", detail.data)

    def test_admin_settings_no_print_pricing_controls(self):
        client = self.app.test_client()
        self.login(client)
        response = client.post(
            "/admin/settings",
            data={
                "shop_name": "Test SRI",
                "shop_phone": "9876543210",
                "shop_address": "Test address",
                "maintenance_message": "Maintenance test",
            },
        )
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            self.assertEqual(
                db.session.get(WebsiteSetting, "shop_name").value,
                "Test SRI",
            )
            self.assertIsNone(db.session.get(WebsiteSetting, "price_bw_per_page"))

    def test_historical_print_payment_mapping_remains_compatible(self):
        with self.app.app_context():
            print_order = PrintOrder(
                order_number="PRINT-HISTORY",
                total_amount=Decimal("25.00"),
                payment_status="paid",
            )
            db.session.add(print_order)
            db.session.flush()
            payment = Payment(
                payment_number="PAY-HISTORY",
                print_order_id=print_order.id,
                payment_method="other",
                amount=Decimal("25.00"),
                payment_status="paid",
            )
            db.session.add(payment)
            db.session.commit()

            stored = db.session.get(Payment, payment.id)
            self.assertEqual(stored.print_order.order_number, "PRINT-HISTORY")

    def test_csrf_protection_is_enabled_for_json_login(self):
        csrf_app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "WTF_CSRF_ENABLED": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                "ADMIN_USERNAME": "admin@example.com",
                "ADMIN_PASSWORD_HASH": generate_password_hash("test-password"),
            }
        )
        with csrf_app.app_context():
            db.create_all()
        response = csrf_app.test_client().post(
            "/admin/login/verify-username",
            json={"username": "admin@example.com"},
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
