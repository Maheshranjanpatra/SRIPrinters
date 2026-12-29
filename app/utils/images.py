import uuid
from io import BytesIO
from flask import current_app
from PIL import Image
import boto3
from botocore.config import Config as BotoConfig


ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def get_b2_client():
    key_id = current_app.config.get("B2_KEY_ID", "")
    application_key = current_app.config.get("B2_APPLICATION_KEY", "")
    region = current_app.config.get("B2_REGION", "")
    endpoint = current_app.config.get("B2_ENDPOINT", "")
    if not all((key_id, application_key, region, endpoint)):
        return None
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name=region,
        aws_access_key_id=key_id,
        aws_secret_access_key=application_key,
        config=BotoConfig(
            signature_version="s3v4",
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def media_url(value):
    if not value:
        return value
    configured = all(
        (
            current_app.config.get("B2_KEY_ID"),
            current_app.config.get("B2_APPLICATION_KEY"),
            current_app.config.get("B2_BUCKET_NAME"),
            current_app.config.get("B2_REGION"),
            current_app.config.get("B2_ENDPOINT"),
        )
    )
    if configured and value.startswith("/static/images/"):
        return "/media/images/" + value[len("/static/images/") :]
    return value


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

    client = get_b2_client()
    bucket = current_app.config.get("B2_BUCKET_NAME", "")
    if client is None or not bucket:
        raise ValueError("Backblaze B2 image storage is not configured.")
    key = f"images/uploads/{uuid.uuid4().hex}.webp"
    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=output.getvalue(),
        ContentType="image/webp",
    )
    return f"/media/{key}"


def delete_image(directory, image_path):
    if not image_path or not image_path.startswith("/media/images/uploads/"):
        return
    try:
        client = get_b2_client()
        bucket = current_app.config.get("B2_BUCKET_NAME", "")
        if client is None or not bucket:
            return
        key = image_path[len("/media/") :]
        client.delete_object(Bucket=bucket, Key=key)
    except Exception:
        current_app.logger.exception("Could not delete image %s", image_path)
