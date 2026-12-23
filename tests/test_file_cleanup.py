import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.models.print_file import PrintFile
from app.models.print_order import PrintOrder
from app.services.file_cleanup import cleanup_files


class FileCleanupTestCase(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.print_directory = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                "PRINT_FILES_FOLDER": self.print_directory.name,
                "TEMPORARY_FOLDER": self.temporary_directory.name,
                "TEMP_FILE_RETENTION_HOURS": 24,
            }
        )
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
        self.temporary_directory.cleanup()
        self.print_directory.cleanup()

    def test_cleanup_removes_expired_abandoned_and_orphaned_files(self):
        with self.app.app_context():
            order = PrintOrder(
                order_number="CLEANUP-TEST",
                payment_status="failed",
                total_amount=Decimal("3.00"),
            )
            db.session.add(order)
            db.session.flush()

            expired_path = Path(self.print_directory.name) / "expired.pdf"
            expired_path.write_bytes(b"%PDF-1.4")
            db.session.add(
                PrintFile(
                    order_id=order.id,
                    original_filename="expired.pdf",
                    stored_filename="expired.pdf",
                    storage_path=str(expired_path),
                    file_extension="pdf",
                    file_size=8,
                    page_count=1,
                    expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
                )
            )
            db.session.commit()

            orphan_path = Path(self.print_directory.name) / "orphan.pdf"
            orphan_path.write_bytes(b"%PDF-1.4")

            abandoned_path = Path(self.temporary_directory.name) / "abandoned.pdf"
            abandoned_path.write_bytes(b"%PDF-1.4")
            old_timestamp = (
                datetime.now(timezone.utc) - timedelta(hours=25)
            ).timestamp()
            os.utime(abandoned_path, (old_timestamp, old_timestamp))

            result = cleanup_files()
            self.assertEqual(result["expired"], 1)
            self.assertEqual(result["abandoned"], 1)
            self.assertEqual(result["orphaned"], 1)

            self.assertFalse(expired_path.exists())
            self.assertFalse(orphan_path.exists())
            self.assertFalse(abandoned_path.exists())
            self.assertIsNone(
                db.session.scalar(
                    select(PrintFile).where(
                        PrintFile.stored_filename == "expired.pdf"
                    )
                )
            )


if __name__ == "__main__":
    unittest.main()
