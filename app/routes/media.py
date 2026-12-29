from pathlib import PurePosixPath
from flask import Blueprint, abort, current_app, redirect
from app.utils.images import get_b2_client

media_bp = Blueprint("media", __name__)

CONTENT_TYPES = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webp": "image/webp",
    ".ico": "image/vnd.microsoft.icon",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}

@media_bp.get("/media/<path:key>")
def media(key):
    parts = PurePosixPath(key).parts
    if not key.startswith("images/") or any(part in {".", ".."} for part in parts):
        abort(404)

    client = get_b2_client()
    bucket = current_app.config.get("B2_BUCKET_NAME", "")
    if client is None or not bucket:
        abort(404)

    content_type = CONTENT_TYPES.get(PurePosixPath(key).suffix.lower())
    params = {"Bucket": bucket, "Key": key}

    if content_type:
        params["ResponseContentType"] = content_type

    url = client.generate_presigned_url(
        "get_object",
        Params=params,
        ExpiresIn=3600,
    )
    response = redirect(url, code=302)
    response.headers["Cache-Control"] = "private, max-age=3000"
    return response