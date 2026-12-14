
import mimetypes
import logging

from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import current_app

from app.utils.file_utils import (
    validate_file,
    save_uploaded_file,
    delete_file
)
from app.utils.page_counter import get_page_count


logger = logging.getLogger(__name__)


def validate_print_file(file):
    return validate_file(
        file,
        current_app.config["ALLOWED_PRINT_EXTENSIONS"],
        current_app.config["MAX_PRINT_FILE_SIZE_MB"]
    )


def get_document_page_count(file_path, extension=None):
    return get_page_count(file_path, extension)


def save_print_document(file, order_number=None):
    metadata = validate_print_file(file)

    storage_directory = current_app.config["PRINT_FILES_FOLDER"]

    file_path = save_uploaded_file(
        file,
        storage_directory
    )

    try:
        extension = metadata["file_extension"]

        page_count = get_document_page_count(
            file_path,
            extension
        )

        retention_hours = current_app.config[
            "PRINT_FILE_RETENTION_HOURS"
        ]

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(hours=retention_hours)
        )

        return {
            "original_filename": metadata["original_filename"],
            "stored_filename": file_path.name,
            "storage_path": str(file_path),
            "file_extension": extension,
            "mime_type": (
                mimetypes.guess_type(
                    metadata["original_filename"]
                )[0]
                or "application/octet-stream"
            ),
            "file_size": metadata["file_size"],
            "page_count": page_count,
            "processing_status": "processed",
            "expires_at": expires_at
        }

    except Exception:
        delete_file(storage_directory, file_path.name)
        raise


def delete_print_document(storage_path):
    if not storage_path:
        return False

    storage_directory = Path(
        current_app.config["PRINT_FILES_FOLDER"]
    ).resolve()

    file_path = Path(storage_path).resolve()

    if not file_path.is_relative_to(storage_directory):
        raise ValueError("Invalid document storage path.")

    return delete_file(storage_directory, file_path.name)
