"""Main public routes and role-based dashboard redirect."""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.services.analytics_service import AnalyticsService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page with featured courses."""
    from app.services.course_service import CourseService

    courses = CourseService.get_published_courses()[:6]
    return render_template("index.html", courses=courses)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Redirect to role-specific dashboard."""
    if current_user.is_admin():
        return redirect(url_for("admin.dashboard"))
    if current_user.is_instructor():
        return redirect(url_for("instructor.dashboard"))
    return redirect(url_for("student.dashboard"))


@main_bp.route("/about")
def about():
    """About page."""
    return render_template("about.html")
