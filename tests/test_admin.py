import time
import unittest
from io import BytesIO
from unittest.mock import Mock, patch
from decimal import Decimal

from werkzeug.security import generate_password_hash
from PIL import Image
from werkzeug.datastructures import FileStorage

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.product import Product
from app.models.business import Banner, BusinessService, WebsiteSetting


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

    def login(self, client, password="test-password"):
        return client.post(
            "/admin/login",
            json={
                "username": "admin@example.com",
                "password": password,
            },
        )

    def test_logout_really_signs_out(self):
        client = self.app.test_client()
        login = self.login(client)
        self.assertEqual(login.status_code, 200)
        self.assertEqual(client.get("/admin/").status_code, 302)
        logout = client.post("/admin/logout")
        self.assertEqual(logout.status_code, 302)
        self.assertEqual(client.get("/admin/").status_code, 302)

    def test_idle_timeout_signs_out_admin(self):
        client = self.app.test_client()
        self.assertEqual(self.login(client).status_code, 200)
        with client.session_transaction() as session:
            session["admin_last_activity"] = time.time() - 3601

        response = client.get("/admin/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/admin/login"))

    def test_five_failed_logins_are_blocked(self):
        client = self.app.test_client()
        response = None
        for _ in range(5):
            response = client.post(
                "/admin/login",
                json={"username": "admin@example.com", "password": "wrong"},
            )
        self.assertEqual(response.status_code, 429)

        blocked = client.post(
            "/admin/login",
            json={"username": "admin@example.com", "password": "test-password"},
        )
        self.assertEqual(blocked.status_code, 429)

    def test_next_is_ignored_and_legacy_login_routes_are_removed(self):
        client = self.app.test_client()
        response = client.post(
            "/admin/login?next=/stationery/",
            json={"username": "admin@example.com", "password": "test-password"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["redirect_url"].endswith("/admin/"))

        for path in (
            "/admin/login/verify-username",
            "/admin/login/authenticate",
            "/admin/login/reset-verification",
        ):
            with self.subTest(path=path):
                self.assertIn(client.post(path).status_code, (404, 405))

    def test_login_page_uses_password_stage_after_username(self):
        client = self.app.test_client()
        response = client.get("/admin/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="usernameSection"', response.data)
        self.assertIn(b'id="passwordSection"', response.data)

    def test_banner_model_settings_and_service_highlights(self):
        with self.app.app_context():
            banner = Banner(
                image_url="https://example.com/test.webp",
                title="Test banner",
                description="Test description",
                sort_order=1,
                is_active=True,
            )
            service = BusinessService(
                name="Test service",
                slug="test-service",
                highlights="One\nTwo",
                is_active=True,
            )
            db.session.add_all([banner, service])
            db.session.add(WebsiteSetting(key="hero_title", value="New hero"))
            db.session.add(WebsiteSetting(key="google_reviews_widget_id", value=""))
            db.session.commit()

        client = self.app.test_client()
        home = client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"New hero", home.data)
        self.assertIn(b"Test banner", home.data)

    def test_admin_banners_page_loads(self):
        client = self.app.test_client()
        self.assertEqual(self.login(client).status_code, 200)
        response = client.get("/admin/banners/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Banner list", response.data)

    def test_media_route_redirects_and_rejects_bad_keys(self):
        with self.app.app_context():
            self.app.config.update({
                "B2_KEY_ID": "key",
                "B2_APPLICATION_KEY": "secret",
                "B2_BUCKET_NAME": "bucket",
                "B2_REGION": "region",
                "B2_ENDPOINT": "https://s3.example.test",
            })
        client = self.app.test_client()
        with patch("app.utils.images.boto3.client") as boto_client:
            s3 = boto_client.return_value
            s3.generate_presigned_url.return_value = "https://signed.example.test/image.webp"
            response = client.get("/media/images/uploads/test.webp")
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.location, "https://signed.example.test/image.webp")
            self.assertEqual(response.headers["Cache-Control"], "private, max-age=3000")
        self.assertEqual(client.get("/media/private/test.webp").status_code, 404)
        self.assertEqual(client.get("/media/images/../secret.webp").status_code, 404)

    def test_upload_and_delete_images_use_b2(self):
        from app.utils.images import delete_image, save_image

        buffer = BytesIO()
        Image.new("RGB", (20, 20), "white").save(buffer, "PNG")
        buffer.seek(0)
        upload = FileStorage(stream=buffer, filename="test.png", content_type="image/png")

        with self.app.app_context():
            self.app.config.update({
                "B2_KEY_ID": "key",
                "B2_APPLICATION_KEY": "secret",
                "B2_BUCKET_NAME": "bucket",
                "B2_REGION": "region",
                "B2_ENDPOINT": "https://s3.example.test",
            })
            with patch("app.utils.images.boto3.client") as boto_client:
                s3 = boto_client.return_value
                path = save_image(upload)
                self.assertTrue(path.startswith("/media/images/uploads/"))
                s3.put_object.assert_called_once()
                delete_image(None, path)
                s3.delete_object.assert_called_once()


if __name__ == "__main__":
    unittest.main()
