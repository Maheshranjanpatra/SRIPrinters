import uuid
from io import BytesIO
from flask import current_app
from PIL import Image
from vercel.blob import sync as blob


ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def save_image(file, directory=None, max_size_mb=4):
    if not file or not file.filename:
        return None

    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size <= 0:
        raise ValueError("The uploaded image is empty.")
    if size > max_size_mb * 1024 * 1024:
        raise ValueError("Images must be 4 MB or smaller.")

    try:
        with Image.open(file.stream) as source:
            image_format = source.format
            if image_format not in ALLOWED_IMAGE_FORMATS:
                raise ValueError("Only JPEG, PNG and WebP images are supported.")
            source.verify()
    except (OSError, ValueError):
        raise ValueError("The uploaded file is not a valid supported image.")

    file.seek(0)
    with Image.open(file.stream) as image:
        image.thumbnail((1600, 1600))
        if image.mode in {"RGBA", "LA"} or "transparency" in image.info:
            image = image.convert("RGBA")
        else:
            image = image.convert("RGB")

        output = BytesIO()
        image.save(output, format="WEBP", quality=88)

    path = f"images/{uuid.uuid4().hex}.webp"
    result = blob.put_blob(
        path,
        output.getvalue(),
        access="public",
        add_random_suffix=True,
        content_type="image/webp",
    )
    return getattr(result, "url", None) or result["url"]


def delete_image(directory, image_path):
    if not image_path:
        return
    try:
        blob.delete_blob(image_path)
    except Exception:
        current_app.logger.exception("Could not delete image %s", image_path)
