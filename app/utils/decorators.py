from functools import wraps

from flask import abort, redirect, request, url_for
from flask_login import current_user, login_required


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not getattr(current_user, "is_active", False):
            abort(403)

        if not getattr(current_user, "is_admin", False):
            return redirect(url_for("auth.login", next=request.url))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    if not allowed_roles:
        raise ValueError("At least one role is required.")

    allowed_roles = {str(role).strip().lower() for role in allowed_roles}

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped_view(*args, **kwargs):
            if not getattr(current_user, "is_active", False):
                abort(403)

            user_role = str(getattr(current_user, "role", "")).strip().lower()

            if user_role not in allowed_roles:
                abort(403)

            return view(*args, **kwargs)

        return wrapped_view

    return decorator


def customer_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not getattr(current_user, "is_active", False):
            abort(403)

        if getattr(current_user, "is_admin", False):
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view
