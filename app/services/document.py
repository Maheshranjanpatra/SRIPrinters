
import logging
import mimetypes
import shutil
import subprocess
import tempfile
import uuid

from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader
from pptx import Presentation
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from flask import current_app


logger = logging.getLogger(__name__)

IMAGE_EXTENSIONS = {"jpg", "jpeg", "png"}


def get_file_extension(filename):
    if not filename or "." not in filename:
        raise ValueError("Invalid filename.")

    return filename.rsplit(".", 1)[1].lower()


def validate_print_file(file):
    if not isinstance(file, FileStorage):
        raise ValueError("Invalid uploaded file.")

    if not file.filename:
        raise ValueError("No file was selected.")

    original_filename = secure_filename(file.filename)

    if not original_filename:
        raise ValueError("Invalid filename.")

    extension = get_file_extension(original_filename)

    allowed_extensions = {
        ext.lower().lstrip(".")
        for ext in current_app.config["ALLOWED_PRINT_EXTENSIONS"]
    }

    if extension not in allowed_extensions:
        raise ValueError(
            f"File format .{extension} is not supported."
        )

    try:
        file.stream.seek(0, 2)
        file_size = file.stream.tell()
        file.stream.seek(0)
    except (OSError, AttributeError):
        raise ValueError("Unable to read the uploaded file.")

    max_size = (
        current_app.config["MAX_PRINT_FILE_SIZE_MB"] * 1024 * 1024
    )

    if file_size <= 0:
        raise ValueError("The uploaded file is empty.")

    if file_size > max_size:
        raise ValueError(
            f"File size exceeds the maximum limit of "
            f"{current_app.config['MAX_PRINT_FILE_SIZE_MB']} MB."
        )

    return {
        "original_filename": original_filename,
        "file_extension": extension,
        "file_size": file_size
    }


def _count_pdf_pages(file_path):
    try:
        reader = PdfReader(str(file_path), strict=False)

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        page_count = len(reader.pages)

        if page_count < 1:
            raise ValueError("The PDF contains no pages.")

        return page_count

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to read the PDF document.") from exc


def _count_presentation_slides(file_path):
    try:
        presentation = Presentation(str(file_path))
        slide_count = len(presentation.slides)

        if slide_count < 1:
            raise ValueError("The presentation contains no slides.")

        return slide_count

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to read the presentation.") from exc


def _count_image_pages(file_path):
    try:
        with Image.open(file_path) as image:
            image.verify()

        return 1

    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded image is invalid.") from exc


def _count_office_document_pages(file_path):
    converter = (
        shutil.which("libreoffice")
        or shutil.which("soffice")
    )

    if not converter:
        raise ValueError(
            "LibreOffice is required to calculate pages for this "
            "document format. Please install LibreOffice or upload a PDF."
        )

    timeout = current_app.config.get(
        "DOCUMENT_CONVERSION_TIMEOUT",
        30
    )

    try:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)

            result = subprocess.run(
                [
                    converter,
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    str(output_directory),
                    str(file_path)
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False
            )

            pdf_path = output_directory / f"{file_path.stem}.pdf"

            if result.returncode != 0 or not pdf_path.is_file():
                logger.error(
                    "Office document conversion failed: %s",
                    result.stderr
                )
                raise ValueError(
                    "Unable to convert the document for page counting."
                )

            return _count_pdf_pages(pdf_path)

    except subprocess.TimeoutExpired as exc:
        raise ValueError(
            "Document conversion took too long."
        ) from exc


def get_document_page_count(file_path, extension=None):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise ValueError("Document file does not exist.")

    extension = (
        extension.lower().lstrip(".")
        if extension
        else file_path.suffix.lower().lstrip(".")
    )

    if extension == "pdf":
        return _count_pdf_pages(file_path)

    if extension in {"pptx"}:
        return _count_presentation_slides(file_path)

    if extension in IMAGE_EXTENSIONS:
        return _count_image_pages(file_path)

    if extension in {"doc", "docx", "ppt"}:
        return _count_office_document_pages(file_path)

    raise ValueError("Unsupported document format.")


def save_print_document(file, order_number):
    metadata = validate_print_file(file)

    storage_directory = Path(
        current_app.config["PRINT_FILES_FOLDER"]
    )

    storage_directory.mkdir(parents=True, exist_ok=True)

    original_filename = metadata["original_filename"]
    extension = metadata["file_extension"]

    stored_filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = storage_directory / stored_filename

    try:
        file.save(file_path)

        page_count = get_document_page_count(
            file_path,
            extension
        )

        retention_hours = current_app.config[
            "PRINT_FILE_RETENTION_HOURS"
        ]

        expires_at = (
            datetime.utcnow()
            + timedelta(hours=retention_hours)
        )

        return {
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "storage_path": str(file_path),
            "file_extension": extension,
            "mime_type": (
                mimetypes.guess_type(original_filename)[0]
                or "application/octet-stream"
            ),
            "file_size": metadata["file_size"],
            "page_count": page_count,
            "processing_status": "processed",
            "expires_at": expires_at
        }

    except Exception:
        if file_path.exists():
            file_path.unlink()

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

    if not file_path.is_file():
        return False

    try:
        file_path.unlink()
        return True

    except OSError:
        logger.exception("Failed to delete print document.")
        return False
