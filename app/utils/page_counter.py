import shutil
import subprocess
import tempfile

from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pptx import Presentation
from pypdf import PdfReader

from flask import current_app


IMAGE_EXTENSIONS = {"jpg", "jpeg", "png"}


def count_pdf_pages(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise ValueError("PDF file does not exist.")

    try:
        reader = PdfReader(str(file_path), strict=False)

        if reader.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        page_count = len(reader.pages)

        if page_count < 1:
            raise ValueError("PDF contains no pages.")

        return page_count

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to read the PDF file.") from exc


def count_presentation_slides(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise ValueError("Presentation file does not exist.")

    try:
        presentation = Presentation(str(file_path))
        slide_count = len(presentation.slides)

        if slide_count < 1:
            raise ValueError("Presentation contains no slides.")

        return slide_count

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "Unable to read the presentation."
        ) from exc


def count_image_pages(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise ValueError("Image file does not exist.")

    try:
        with Image.open(file_path) as image:
            image.verify()

        return 1

    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Invalid image file.") from exc


def count_office_document_pages(file_path):
    file_path = Path(file_path)

    converter = (
        shutil.which("libreoffice")
        or shutil.which("soffice")
    )

    if not converter:
        raise RuntimeError(
            "LibreOffice is required for Office document page counting."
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
                raise ValueError(
                    "Unable to convert Office document to PDF."
                )

            return count_pdf_pages(pdf_path)

    except subprocess.TimeoutExpired as exc:
        raise ValueError(
            "Document conversion timed out."
        ) from exc


def get_page_count(file_path, extension=None):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise ValueError("Document file does not exist.")

    extension = (
        str(extension).lower().lstrip(".")
        if extension
        else file_path.suffix.lower().lstrip(".")
    )

    if extension == "pdf":
        return count_pdf_pages(file_path)

    if extension == "pptx":
        return count_presentation_slides(file_path)

    if extension in IMAGE_EXTENSIONS:
        return count_image_pages(file_path)

    if extension in {"doc", "docx", "ppt"}:
        return count_office_document_pages(file_path)

    raise ValueError("Unsupported document format.")
