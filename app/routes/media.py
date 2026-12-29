from flask import Blueprint, abort, current_app, redirect

from app.utils.images import get_b2_client

media_bp = Blueprint("media", __name__)


@media_bp.get("/media/<path:key>")
def media(key):
    if not key.startswith("images/") or ".." in key:
        abort(404)

    client = get_b2_client()
    bucket = current_app.config.get("B2_BUCKET_NAME", "")
    if client is None or not bucket:
        abort(404)

    url = client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=3600,
    )
    response = redirect(url, code=302)
    response.headers["Cache-Control"] = "private, max-age=3000"
    return response
