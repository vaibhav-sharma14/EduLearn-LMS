"""Role-based access control decorators."""

from functools import wraps

from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(*roles):
    """Restrict route access to specific user roles."""

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                flash("You do not have permission to access this page.", "danger")
                abort(403)
            return f(*args, **kwargs)

        return decorated_function

    return decorator


def admin_required(f):
    """Shortcut decorator for admin-only routes."""
    return role_required("admin")(f)


def instructor_required(f):
    """Shortcut decorator for instructor-only routes."""
    return role_required("instructor", "admin")(f)


def student_required(f):
    """Shortcut decorator for student-only routes."""
    return role_required("student")(f)
