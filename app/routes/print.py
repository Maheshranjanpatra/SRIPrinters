import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from flask_login import current_user
from sqlalchemy import select
from werkzeug.exceptions import RequestEntityTooLarge

from app.extensions import db
from app.models.payment import Payment
from app.models.print_file import PrintFile
from app.models.print_order import PrintOrder
from app.services.notification import notify_order_created
from app.services.order import create_print_order
from app.services.payment import create_payment
from app.utils.file_utils import (
    delete_file,
    generate_stored_filename,
    resolve_storage_path,
    save_uploaded_file,
    validate_file,
)
from app.utils.page_counter import get_page_count

print_bp = Blueprint("print", __name__, url_prefix="/print")


def customer_required():
    if not current_user.is_authenticated or current_user.is_admin:
        return jsonify(
            {
                "success": False,
                "message": "Please sign in to continue.",
                "redirect": url_for("account.login", next=url_for("print.print_page")),
            }
        ), 401

    if not current_user.profile_completed:
        return jsonify(
            {
                "success": False,
                "message": "Complete your profile before placing a print order.",
                "redirect": url_for("account.complete_profile"),
            }
        ), 403

    return None


@print_bp.get("/")
def print_page():
    if not current_user.is_authenticated or current_user.is_admin:
        return redirect(url_for("account.login", next=url_for("print.print_page")))

    if not current_user.profile_completed:
        return redirect(url_for("account.complete_profile"))

    return render_template("pages/print.html")


@print_bp.post("/api/upload")
def upload_document():
    auth_error = customer_required()

    if auth_error:
        return auth_error

    try:
        uploaded_file = request.files.get("document")
    except RequestEntityTooLarge:
        return jsonify(
            {
                "success": False,
                "message": (
                    f"File exceeds the maximum size of "
                    f"{current_app.config['MAX_PRINT_FILE_SIZE_MB']} MB."
                ),
            }
        ), 413

    if uploaded_file is None:
        return jsonify(
            {
                "success": False,
                "message": "Select a document first.",
            }
        ), 400

    stored_filename = None

    try:
        file_data = validate_file(
            uploaded_file,
            current_app.config["ALLOWED_PRINT_EXTENSIONS"],
            current_app.config["MAX_PRINT_FILE_SIZE_MB"],
        )

        stored_filename = generate_stored_filename(file_data["file_extension"])

        temporary_path = save_uploaded_file(
            uploaded_file, current_app.config["TEMPORARY_FOLDER"], stored_filename
        )

        page_count = get_page_count(temporary_path, file_data["file_extension"])

        upload_token = secrets.token_urlsafe(24)

        session["pending_print_upload"] = {
            "token": upload_token,
            "stored_filename": stored_filename,
            "original_filename": file_data["original_filename"],
            "file_extension": file_data["file_extension"],
            "file_size": file_data["file_size"],
            "mime_type": uploaded_file.mimetype,
            "page_count": page_count,
        }

        return jsonify(
            {
                "success": True,
                "upload_token": upload_token,
                "filename": file_data["original_filename"],
                "file_size": file_data["file_size"],
                "page_count": page_count,
            }
        )

    except (ValueError, RuntimeError) as exc:
        if stored_filename:
            delete_file(current_app.config["TEMPORARY_FOLDER"], stored_filename)

        return jsonify({"success": False, "message": str(exc)}), 400

    except Exception:
        if stored_filename:
            delete_file(current_app.config["TEMPORARY_FOLDER"], stored_filename)

        current_app.logger.exception("Print document upload failed")

        return jsonify(
            {"success": False, "message": "Unable to upload your document."}
        ), 500


@print_bp.post("/api/upload/cancel")
def cancel_upload():
    pending = session.get("pending_print_upload")
    data = request.get_json(silent=True) or {}

    if pending and data.get("upload_token") == pending.get("token"):
        delete_file(current_app.config["TEMPORARY_FOLDER"], pending["stored_filename"])
        session.pop("pending_print_upload", None)

    return jsonify({"success": True})


@print_bp.post("/api/orders")
def create_print_payment_order():
    auth_error = customer_required()

    if auth_error:
        return auth_error

    data = request.get_json(silent=True) or {}
    pending = session.get("pending_print_upload")

    upload_token = str(data.get("upload_token") or "")

    if not pending or not upload_token or upload_token != pending.get("token"):
        return jsonify(
            {
                "success": False,
                "message": "Your uploaded document has expired. Upload it again.",
            }
        ), 400

    temporary_path = resolve_storage_path(
        current_app.config["TEMPORARY_FOLDER"], pending["stored_filename"]
    )

    if not temporary_path.is_file():
        session.pop("pending_print_upload", None)

        return jsonify(
            {
                "success": False,
                "message": "Your uploaded document is no longer available. Upload it again.",
            }
        ), 400

    selected_page = str(data.get("selected_page", "all")).strip()

    page_selection = "all"
    page_range_start = None
    page_range_end = None

    if selected_page != "all":
        try:
            selected_page_number = int(selected_page)
        except (TypeError, ValueError):
            return jsonify(
                {"success": False, "message": "Invalid page selection."}
            ), 400

        page_selection = "range"
        page_range_start = selected_page_number
        page_range_end = selected_page_number

    destination_path = None
    moved_document = False
    try:
        order = create_print_order(
            commit=False,
            customer_name=current_user.name,
            customer_phone=current_user.phone,
            customer_email=current_user.email,
            total_pages=int(pending["page_count"]),
            print_type=data.get("print_type", "bw"),
            sides=data.get("sides", "single"),
            copies=int(data.get("copies", 1)),
            page_selection=page_selection,
            page_range_start=page_range_start,
            page_range_end=page_range_end,
        )

        destination_path = resolve_storage_path(
            current_app.config["PRINT_FILES_FOLDER"], pending["stored_filename"]
        )

        temporary_path.replace(destination_path)
        moved_document = True

        now = datetime.now(timezone.utc)
        retention_hours = int(current_app.config["PRINT_FILE_RETENTION_HOURS"])

        print_file = PrintFile(
            order_id=order.id,
            original_filename=pending["original_filename"],
            stored_filename=pending["stored_filename"],
            storage_path=str(destination_path),
            file_extension=pending["file_extension"],
            mime_type=pending.get("mime_type"),
            file_size=int(pending["file_size"]),
            page_count=int(pending["page_count"]),
            processing_status="uploaded",
            expires_at=now + timedelta(hours=retention_hours),
        )

        db.session.add(print_file)
        db.session.commit()

        payment = create_payment(
            payment_number=f"DEMO-{secrets.token_hex(10).upper()}",
            payment_method="other",
            amount=order.total_amount,
            print_order_id=order.id,
        )

        notify_order_created(order, "print")

        session.pop("pending_print_upload", None)

        return jsonify(
            {
                "success": True,
                "order_number": order.order_number,
                "payment_number": payment.payment_number,
                "payment_url": url_for(
                    "demo_payment.gateway_page", payment_number=payment.payment_number
                ),
            }
        )

    except (ValueError, RuntimeError) as exc:
        db.session.rollback()
        if moved_document and destination_path:
            delete_file(current_app.config["PRINT_FILES_FOLDER"], destination_path.name)

        return jsonify({"success": False, "message": str(exc)}), 400

    except Exception:
        db.session.rollback()
        if moved_document and destination_path:
            delete_file(current_app.config["PRINT_FILES_FOLDER"], destination_path.name)
        current_app.logger.exception("Print order creation failed")

        return jsonify(
            {"success": False, "message": "Unable to prepare your print order."}
        ), 500


@print_bp.get("/order/<string:order_number>")
def order_confirmation(order_number):
    if not current_user.is_authenticated:
        return redirect(url_for("account.login", next=request.url))

    order = db.session.scalar(
        select(PrintOrder).where(
            PrintOrder.order_number == order_number,
            PrintOrder.customer_email == current_user.email,
        )
    )

    if order is None:
        abort(404)

    payment = db.session.scalar(
        select(Payment).where(Payment.print_order_id == order.id)
    )

    return render_template(
        "pages/print_order_confirmation.html", order=order, payment=payment
    )


@print_bp.get("/files/<int:file_id>/download")
def download_print_file(file_id):
    if not current_user.is_authenticated:
        abort(401)

    print_file = db.session.get(PrintFile, file_id)
    if print_file is None:
        abort(404)

    if not getattr(current_user, "is_admin", False):
        if (
            not getattr(current_user, "email", None)
            or print_file.order.customer_email != current_user.email
        ):
            abort(403)

    try:
        storage_directory = Path(current_app.config["PRINT_FILES_FOLDER"]).resolve()
        file_path = Path(print_file.storage_path).resolve()
    except (OSError, TypeError, ValueError):
        abort(404)

    if not file_path.is_relative_to(storage_directory) or not file_path.is_file():
        abort(404)

    return send_file(
        file_path, as_attachment=True, download_name=print_file.original_filename
    )
