import unittest

from app import create_app


class ApplicationCleanupTestCase(unittest.TestCase):
    def test_removed_print_cleanup_command_is_not_registered(self):
        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            }
        )
        self.assertNotIn("cleanup-files", app.cli.commands)

    def test_print_configuration_is_not_required_for_startup(self):
        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            }
        )
        self.assertNotIn("PRINT_FILES_FOLDER", app.config)
        self.assertNotIn("MAX_PRINT_FILE_SIZE_MB", app.config)
        self.assertIn("PRODUCT_IMAGES_FOLDER", app.config)


if __name__ == "__main__":
    unittest.main()
