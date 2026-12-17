import unittest
import tempfile
import io
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from PIL import Image
from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.customer import Customer
from app.models.print_order import PrintOrder
from app.models.print_file import PrintFile
from app.models.product import Product
from app.models.inventory import Inventory, InventoryMovement
from app.models.payment import Payment
from app.models.business import WebsiteSetting, BusinessService, Purchase
from app.models.announcement import Announcement
from app.services.settings import get_numeric_setting, get_website_setting


class AdminTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "ADMIN_USERNAME": "admin@example.com",
            "ADMIN_PASSWORD": "Strong-Test-Password-123!",
            "ADMIN_LOGIN_MAX_ATTEMPTS": 2,
            "DELIVERY_ROUTING_PROVIDER": "local",
        })
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()

    def test_login_logout_and_authorization(self):
        client = self.app.test_client()
        denied = client.get("/admin/")
        self.assertIn(denied.status_code, (302, 403))

        response = client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        self.assertEqual(response.status_code, 302)

        dashboard = client.get("/admin/")
        self.assertEqual(dashboard.status_code, 200)

        logout = client.post("/admin/logout")
        self.assertEqual(logout.status_code, 302)
        denied_again = client.get("/admin/")
        self.assertIn(denied_again.status_code, (302, 403))

    def test_all_admin_pages_render_for_authenticated_admin(self):
        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        paths = (
            "/admin/",
            "/admin/orders",
            "/admin/products/",
            "/admin/inventory/",
            "/admin/services",
            "/admin/inquiries/",
            "/admin/announcements",
            "/admin/payments",
            "/admin/purchases",
            "/admin/expenses",
            "/admin/reports",
            "/admin/settings",
            "/admin/print-orders/",
            "/admin/shop-orders/",
        )
        for path in paths:
            with self.subTest(path=path):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_invalid_credentials_and_desktop_detection_is_not_used(self):
        client = self.app.test_client()
        response = client.post("/admin/login", data={
            "email": "wrong@example.com",
            "password": "wrong",
        })
        self.assertEqual(response.status_code, 401)

        mobile = client.get("/admin/login", headers={"User-Agent": "Mozilla/5.0 (iPhone)"})
        self.assertEqual(mobile.status_code, 200)

    def test_add_product_creates_public_catalogue_entry(self):
        client = self.app.test_client()
        with self.app.app_context():
            category = Category(name="Notebooks", slug="notebooks", sort_order=1)
            db.session.add(category)
            db.session.commit()
            category_id = category.id

        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.post("/admin/products/save", data={
            "name": "Test Notebook",
            "description": "Test description",
            "category_id": str(category_id),
            "price": "125.50",
            "stock": "12",
            "reorder_level": "3",
            "is_active": "on",
        })
        self.assertEqual(response.status_code, 302)

        catalogue = client.get("/stationery/api/products")
        self.assertEqual(catalogue.status_code, 200)
        products = catalogue.get_json()["products"]
        self.assertTrue(any(product["title"] == "Test Notebook" for product in products))

    def test_product_image_upload_is_validated_and_public(self):
        with tempfile.TemporaryDirectory() as folder:
            self.app.config["PRODUCT_IMAGES_FOLDER"] = folder
            with self.app.app_context():
                category = Category(name="Image Category", slug="image-category")
                db.session.add(category)
                db.session.commit()
                category_id = category.id

            client = self.app.test_client()
            client.post("/admin/login", data={
                "email": "admin@example.com",
                "password": "Strong-Test-Password-123!",
            })
            image_stream = io.BytesIO()
            Image.new("RGB", (20, 20), "blue").save(image_stream, format="PNG")
            image_stream.seek(0)
            response = client.post(
                "/admin/products/save",
                data={
                    "name": "Image Product",
                    "category_id": str(category_id),
                    "price": "10",
                    "stock": "1",
                    "is_active": "on",
                    "image": (image_stream, "image.png"),
                },
                content_type="multipart/form-data",
            )
            self.assertEqual(response.status_code, 302)

            with self.app.app_context():
                product = db.session.scalar(
                    select(Product).where(Product.name == "Image Product")
                )
                image_path = product.image_path
            self.assertTrue(image_path)
            image_response = client.get(image_path)
            self.assertEqual(image_response.status_code, 200)
            image_response.close()

            invalid_stream = io.BytesIO(b"not an image")
            invalid = client.post(
                "/admin/products/save",
                data={
                    "name": "Invalid Image Product",
                    "category_id": str(category_id),
                    "price": "10",
                    "stock": "1",
                    "is_active": "on",
                    "image": (invalid_stream, "image.png"),
                },
                content_type="multipart/form-data",
            )
            self.assertEqual(invalid.status_code, 302)
            with self.app.app_context():
                self.assertIsNone(
                    db.session.scalar(
                        select(Product).where(Product.name == "Invalid Image Product")
                    )
                )

    def test_private_print_file_requires_owner_or_admin(self):
        with tempfile.TemporaryDirectory() as folder:
            self.app.config["PRINT_FILES_FOLDER"] = folder
            with self.app.app_context():
                owner = Customer(
                    google_sub="owner-sub",
                    email="owner@example.com",
                    name="Owner",
                    is_active=True,
                    profile_completed=True,
                )
                other = Customer(
                    google_sub="other-sub",
                    email="other@example.com",
                    name="Other",
                    is_active=True,
                    profile_completed=True,
                )
                order = PrintOrder(
                    order_number="PRINT-TEST",
                    customer_name="Owner",
                    customer_phone="1234567890",
                    customer_email="owner@example.com",
                    print_type="bw",
                    sides="single",
                    paper_size="A4",
                    copies=1,
                    page_count=1,
                    page_selection="all",
                    subtotal=Decimal("3.00"),
                    total_amount=Decimal("3.00"),
                )
                db.session.add_all([owner, other, order])
                db.session.flush()
                file_path = Path(folder) / "private.pdf"
                file_path.write_bytes(b"%PDF-1.4 private")
                print_file = PrintFile(
                    order_id=order.id,
                    original_filename="private.pdf",
                    stored_filename="private.pdf",
                    storage_path=str(file_path),
                    file_extension="pdf",
                    file_size=15,
                    page_count=1,
                )
                db.session.add(print_file)
                db.session.commit()
                file_id = print_file.id
                owner_id = owner.id
                other_id = other.id

            client = self.app.test_client()
            self.assertEqual(client.get(f"/print/files/{file_id}/download").status_code, 401)
            self.assertEqual(client.get("/storage/print_files/private.pdf").status_code, 404)

            with client.session_transaction() as session:
                session["_user_id"] = f"customer:{other_id}"
                session["_fresh"] = True
            self.assertEqual(client.get(f"/print/files/{file_id}/download").status_code, 403)

            with client.session_transaction() as session:
                session["_user_id"] = f"customer:{owner_id}"
                session["_fresh"] = True
            download_response = client.get(f"/print/files/{file_id}/download")
            self.assertEqual(download_response.status_code, 200)
            download_response.close()

    def test_login_rate_limit_uses_database_attempts(self):
        client = self.app.test_client()
        for _ in range(2):
            response = client.post("/admin/login", data={
                "email": "wrong@example.com",
                "password": "wrong",
            })
            self.assertEqual(response.status_code, 401)
        blocked = client.post("/admin/login", data={
            "email": "wrong@example.com",
            "password": "wrong",
        })
        self.assertEqual(blocked.status_code, 429)

    def test_admin_settings_persist_and_apply_to_backend(self):
        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.post("/admin/settings", data={
            "shop_name": "Test SRI",
            "shop_phone": "1234567890",
            "shop_address": "Test address",
            "price_bw_per_page": "4.50",
            "price_color_per_page": "11.25",
            "delivery_base_price": "25",
            "delivery_price_per_km": "6",
            "maintenance_message": "Temporarily unavailable",
        })
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            self.assertEqual(get_website_setting("shop_name"), "Test SRI")
            self.assertEqual(get_numeric_setting("price_bw_per_page", 3), 4.5)
            self.assertEqual(
                db.session.get(WebsiteSetting, "maintenance_mode").value,
                "false",
            )

    def test_report_csv_contains_real_filtered_metrics(self):
        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.get(
            "/admin/reports?format=csv&start=2026-01-01&end=2026-12-31"
        )
        self.assertEqual(response.status_code, 200)
        csv_data = response.data.decode("utf-8")
        self.assertIn("Metric", csv_data)
        self.assertIn("Gross Sales", csv_data)
        self.assertIn("Estimated Surplus", csv_data)

    def test_admin_can_update_order_status_without_payment_change(self):
        with self.app.app_context():
            order = PrintOrder(
                order_number="PRINT-STATUS",
                customer_name="Status Customer",
                customer_phone="1234567890",
                customer_email="status@example.com",
                print_type="bw",
                sides="single",
                paper_size="A4",
                copies=1,
                page_count=1,
                page_selection="all",
                subtotal=Decimal("3.00"),
                total_amount=Decimal("3.00"),
                order_status="pending",
                payment_status="pending",
            )
            db.session.add(order)
            db.session.commit()
            order_id = order.id

        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.post(
            f"/admin/orders/print/{order_id}/status",
            data={"order_status": "processing"},
        )
        self.assertEqual(response.status_code, 302)
        detail = client.get(f"/admin/orders/print/{order_id}")
        self.assertEqual(detail.status_code, 200)
        with self.app.app_context():
            order = db.session.get(PrintOrder, order_id)
            self.assertEqual(order.order_status, "processing")
            self.assertEqual(order.payment_status, "pending")

    def test_maintenance_mode_blocks_public_but_not_admin(self):
        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        client.post("/admin/settings", data={
            "shop_name": "Test SRI",
            "shop_phone": "1234567890",
            "shop_address": "Test address",
            "price_bw_per_page": "3",
            "price_color_per_page": "10",
            "delivery_base_price": "20",
            "delivery_price_per_km": "5",
            "maintenance_mode": "on",
            "maintenance_message": "Maintenance test",
        })
        self.assertEqual(client.get("/").status_code, 503)
        self.assertEqual(client.get("/admin/settings").status_code, 200)

    def test_services_and_announcements_are_created_and_public(self):
        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        service_response = client.post("/admin/services", data={
            "name": "Document Assistance",
            "description": "Help with documents",
            "price_label": "From Rs. 50",
            "required_documents": "Identity document",
            "display_order": "1",
            "is_active": "on",
        })
        self.assertEqual(service_response.status_code, 200)
        announcement_response = client.post("/admin/announcements", data={
            "title": "Test announcement",
            "content": "Announcement content",
            "announcement_type": "offer",
            "link_url": "/stationery/",
            "is_active": "on",
            "is_pinned": "on",
        })
        self.assertEqual(announcement_response.status_code, 200)

        with self.app.app_context():
            self.assertIsNotNone(
                db.session.scalar(
                    select(BusinessService).where(BusinessService.name == "Document Assistance")
                )
            )
            self.assertIsNotNone(
                db.session.scalar(
                    select(Announcement).where(Announcement.title == "Test announcement")
                )
            )
        self.assertIn(b"Document Assistance", client.get("/services/").data)
        self.assertIn(b"Test announcement", client.get("/").data)

    def test_inventory_adjustment_records_movement_and_prevents_negative(self):
        with self.app.app_context():
            category = Category(name="Inventory Category", slug="inventory-category")
            product = Product(
                name="Inventory Product",
                slug="inventory-product",
                category=category,
                price=Decimal("10"),
            )
            inventory = Inventory(product=product, quantity=5, reorder_level=2)
            db.session.add_all([category, product, inventory])
            db.session.commit()
            product_id = product.id

        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.post(
            f"/admin/inventory/{product_id}/adjust",
            data={"quantity_change": "3", "movement_type": "purchase", "note": "Test restock"},
        )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            inventory = db.session.scalar(
                select(Inventory).where(Inventory.product_id == product_id)
            )
            self.assertEqual(inventory.quantity, 8)
            movement = db.session.scalar(
                select(InventoryMovement).where(
                    InventoryMovement.inventory_id == inventory.id
                )
            )
            self.assertEqual(movement.quantity_change, 3)

        negative = client.post(
            f"/admin/inventory/{product_id}/adjust",
            data={"quantity_change": "-20", "movement_type": "adjustment"},
        )
        self.assertEqual(negative.status_code, 302)
        with self.app.app_context():
            inventory = db.session.scalar(
                select(Inventory).where(Inventory.product_id == product_id)
            )
            self.assertEqual(inventory.quantity, 8)

    def test_purchase_record_updates_inventory_transactionally(self):
        with self.app.app_context():
            category = Category(name="Purchase Category", slug="purchase-category")
            product = Product(
                name="Purchase Product",
                slug="purchase-product",
                category=category,
                price=Decimal("10"),
            )
            inventory = Inventory(product=product, quantity=2, reorder_level=1)
            db.session.add_all([category, product, inventory])
            db.session.commit()
            product_id = product.id

        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        response = client.post("/admin/purchases", data={
            "supplier_name": "Test Supplier",
            "description": "Test purchase",
            "product_id": str(product_id),
            "quantity": "4",
            "unit_cost": "7.50",
            "category": "supplies",
        })
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            purchase = db.session.scalar(
                select(Purchase).where(Purchase.description == "Test purchase")
            )
            inventory = db.session.scalar(
                select(Inventory).where(Inventory.product_id == product_id)
            )
            movement = db.session.scalar(
                select(InventoryMovement).where(
                    InventoryMovement.reference == purchase.purchase_number
                )
            )
            self.assertEqual(purchase.product_id, product_id)
            self.assertEqual(purchase.total_cost, Decimal("30.00"))
            self.assertEqual(inventory.quantity, 6)
            self.assertEqual(movement.quantity_change, 4)

    def test_payment_verification_and_refund_are_audited_and_consistent(self):
        with self.app.app_context():
            order = PrintOrder(
                order_number="PRINT-PAYMENT",
                customer_name="Payment Customer",
                customer_phone="1234567890",
                customer_email="payment@example.com",
                print_type="bw",
                sides="single",
                paper_size="A4",
                copies=1,
                page_count=1,
                page_selection="all",
                subtotal=Decimal("10.00"),
                total_amount=Decimal("10.00"),
                payment_status="pending",
            )
            db.session.add(order)
            db.session.flush()
            payment = Payment(
                payment_number="PAY-TEST",
                print_order_id=order.id,
                payment_method="other",
                amount=Decimal("10.00"),
                payment_status="pending",
            )
            db.session.add(payment)
            db.session.commit()
            payment_id = payment.id
            order_id = order.id

        client = self.app.test_client()
        client.post("/admin/login", data={
            "email": "admin@example.com",
            "password": "Strong-Test-Password-123!",
        })
        verify = client.post(
            f"/admin/payments/{payment_id}/verify",
            data={"transaction_id": "TX-123", "note": "Test verification"},
        )
        self.assertEqual(verify.status_code, 302)
        refund = client.post(
            f"/admin/payments/{payment_id}/refund",
            data={"amount": "2.50", "note": "Test refund"},
        )
        self.assertEqual(refund.status_code, 302)

        with self.app.app_context():
            payment = db.session.get(Payment, payment_id)
            order = db.session.get(PrintOrder, order_id)
            self.assertEqual(payment.payment_status, "partially_refunded")
            self.assertEqual(payment.refunded_amount, Decimal("2.50"))
            self.assertEqual(order.payment_status, "partially_refunded")


if __name__ == "__main__":
    unittest.main()
