from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import current_app
from sqlalchemy import select

from app.extensions import db
from app.models.print_file import PrintFile
from app.models.print_order import PrintOrder
from app.utils.file_utils import resolve_storage_path


def cleanup_expired_print_files():
    now = datetime.now(timezone.utc)
    expired_files = db.session.scalars(
        select(PrintFile)
        .join(PrintOrder)
        .where(
            PrintFile.expires_at.is_not(None),
            PrintFile.expires_at <= now,
            PrintOrder.payment_status != "pending",
        )
    ).all()

    deleted = 0

    for print_file in expired_files:
        try:
            file_path = resolve_storage_path(
                current_app.config["PRINT_FILES_FOLDER"],
                print_file.stored_filename,
            )
            if file_path.is_file():
                file_path.unlink()
        except OSError:
            current_app.logger.exception(
                "Unable to delete expired print file %s",
                print_file.stored_filename,
            )
            continue

        db.session.delete(print_file)
        deleted += 1

    db.session.commit()
    return deleted


def cleanup_abandoned_temporary_files():
    cutoff = datetime.now(timezone.utc) - timedelta(
        hours=int(current_app.config["TEMP_FILE_RETENTION_HOURS"])
    )
    temporary_directory = Path(current_app.config["TEMPORARY_FOLDER"])

    deleted = 0

    if not temporary_directory.is_dir():
        return deleted

    for file_path in temporary_directory.iterdir():
        if not file_path.is_file():
            continue

        try:
            modified_at = datetime.fromtimestamp(
                file_path.stat().st_mtime,
                tz=timezone.utc,
            )
            if modified_at <= cutoff:
                file_path.unlink()
                deleted += 1
        except OSError:
            current_app.logger.exception(
                "Unable to delete abandoned temporary file %s",
                file_path.name,
            )

    return deleted


def cleanup_orphaned_print_files():
    referenced_names = set(
        db.session.scalars(select(PrintFile.stored_filename)).all()
    )
    print_directory = Path(current_app.config["PRINT_FILES_FOLDER"])

    deleted = 0

    if not print_directory.is_dir():
        return deleted

    for file_path in print_directory.iterdir():
        if file_path.is_file() and file_path.name not in referenced_names:
            try:
                file_path.unlink()
                deleted += 1
            except OSError:
                current_app.logger.exception(
                    "Unable to delete orphaned print file %s",
                    file_path.name,
                )

    return deleted


def cleanup_files():
    expired = cleanup_expired_print_files()
    abandoned = cleanup_abandoned_temporary_files()
    orphaned = cleanup_orphaned_print_files()
    return {
        "expired": expired,
        "abandoned": abandoned,
        "orphaned": orphaned,
    }
