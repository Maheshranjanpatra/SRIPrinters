import uuid
from pathlib import Path

from PIL import Image
from werkzeug.utils import secure_filename


ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def save_image(file, directory, max_size_mb=5):
    if not file or not file.filename:
        return None

    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size <= 0:
        raise ValueError("The uploaded image is empty.")
    if size > max_size_mb * 1024 * 1024:
        raise ValueError(f"Images must be {max_size_mb} MB or smaller.")

    try:
        with Image.open(file.stream) as image:
            image_format = image.format
            if image_format not in ALLOWED_IMAGE_FORMATS:
                raise ValueError("Only JPEG, PNG and WebP images are supported.")
            image.verify()
    except (OSError, ValueError):
        raise ValueError("The uploaded file is not a valid supported image.")

    extension = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}[image_format]
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / secure_filename(f"{uuid.uuid4().hex}{extension}")

    file.seek(0)
    with Image.open(file.stream) as image:
        image = image.convert("RGB")
        image.thumbnail((1600, 1600))
        image.save(destination, quality=88)
    return destination


def delete_image(directory, image_path):
    if not image_path:
        return
    filename = Path(str(image_path)).name
    if not filename:
        return
    try:
        base = Path(directory).resolve()
        file_path = (base / filename).resolve()
        if file_path.is_relative_to(base) and file_path.is_file():
            file_path.unlink()
    except OSError:
        return
