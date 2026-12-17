from datetime import datetime, timezone

from flask import request

from app.extensions import db
from app.models.business import AdminAuditLog


def audit_action(action, entity_type, entity_id=None, details=None, admin_id=None):
    log = AdminAuditLog(
        admin_id=admin_id,
        action=str(action).strip().lower(),
        entity_type=str(entity_type).strip(),
        entity_id=str(entity_id) if entity_id is not None else None,
        details=details,
        ip_address=request.remote_addr if request else None,
    )
    db.session.add(log)
