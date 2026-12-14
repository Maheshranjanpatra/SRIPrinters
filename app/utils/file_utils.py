
import uuid
from pathlib import Path

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


def get_file_extension(filename):
    if not filename or "." not in filename:
        raise ValueError("Invalid filename.")

    return filename.rsplit(".", 1)[1].lower()


def sanitize_filename(filename):
    if not filename:
        raise ValueError("Filename is required.")

    filename = secure_filename(filename)

    if not filename:
        raise ValueError("Invalid filename.")

    return filename


def get_file_size(file):
    if not isinstance(file, FileStorage):
        raise ValueError("Invalid uploaded file.")

    try:
        file.stream.seek(0, 2)
        size = file.stream.tell()
        file.stream.seek(0)
    except (OSError, AttributeError):
        raise ValueError("Unable to read uploaded file.")

    if size <= 0:
        raise ValueError("Uploaded file is empty.")

    return size


def validate_file(file, allowed_extensions, max_size_mb):
    if not isinstance(file, FileStorage):
        raise ValueError("Invalid uploaded file.")

    if not file.filename:
        raise ValueError("No file was selected.")

    original_filename = sanitize_filename(file.filename)
    extension = get_file_extension(original_filename)

    allowed_extensions = {
        str(ext).lower().lstrip(".")
        for ext in allowed_extensions
    }

    if extension not in allowed_extensions:
        raise ValueError(
            f"File format .{extension} is not supported."
        )

    file_size = get_file_size(file)
    max_size = int(max_size_mb * 1024 * 1024)

    if file_size > max_size:
        raise ValueError(
            f"File exceeds the maximum size of {max_size_mb} MB."
        )

    return {
        "original_filename": original_filename,
        "file_extension": extension,
        "file_size": file_size
    }


def generate_stored_filename(extension):
    extension = str(extension).lower().lstrip(".")

    if not extension.isalnum():
        raise ValueError("Invalid file extension.")

    return f"{uuid.uuid4().hex}.{extension}"


def resolve_storage_path(directory, filename=None):
    base_directory = Path(directory).resolve()
    base_directory.mkdir(parents=True, exist_ok=True)

    if filename is None:
        return base_directory

    file_path = (base_directory / filename).resolve()

    if not file_path.is_relative_to(base_directory):
        raise ValueError("Invalid storage path.")

    return file_path


def save_uploaded_file(file, directory, stored_filename=None):
    if not isinstance(file, FileStorage):
        raise ValueError("Invalid uploaded file.")

    if not file.filename:
        raise ValueError("No file was selected.")

    original_filename = sanitize_filename(file.filename)
    extension = get_file_extension(original_filename)

    if stored_filename is None:
        stored_filename = generate_stored_filename(extension)

    file_path = resolve_storage_path(directory, stored_filename)

    if file_path.exists():
        raise FileExistsError("A file with this name already exists.")

    try:
        file.save(file_path)
        return file_path

    except Exception:
        if file_path.exists():
            file_path.unlink()
        raise


def delete_file(directory, filename):
    if not filename:
        return False

    file_path = resolve_storage_path(directory, filename)

    if not file_path.is_file():
        return False

    try:
        file_path.unlink()
        return True
    except OSError:
        return False
