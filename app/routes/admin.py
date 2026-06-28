"""Admin dashboard and management routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.security import generate_password_hash

from app.database import db
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.services.analytics_service import AnalyticsService
from app.utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    """Admin analytics dashboard."""
    stats = AnalyticsService.get_admin_stats()
    return render_template("admin/dashboard.html", stats=stats)


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    """List and manage all users."""
    role_filter = request.args.get("role", "")
    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    all_users = query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users, role_filter=role_filter)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user(user_id):
    """Activate or deactivate a user account."""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for("admin.users"))

    user.is_active = not user.is_active
    db.session.commit()
    status = "activated" if user.is_active else "deactivated"
    flash(f"User {user.username} has been {status}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user account."""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "danger")
        return redirect(url_for("admin.users"))

    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.username} has been deleted.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_user():
    """Admin creates a new user."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        role = request.form.get("role", "student")

        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "danger")
            return render_template("admin/create_user.html")

        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role,
        )
        user.set_password(password or "Password123")
        db.session.add(user)
        db.session.commit()
        flash(f"User {username} created successfully.", "success")
        return redirect(url_for("admin.users"))

    return render_template("admin/create_user.html")


@admin_bp.route("/courses")
@login_required
@admin_required
def courses():
    """Manage all courses."""
    all_courses = Course.query.order_by(Course.created_at.desc()).all()
    return render_template("admin/courses.html", courses=all_courses)


@admin_bp.route("/courses/<int:course_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_course(course_id):
    """Publish or unpublish a course."""
    course = Course.query.get_or_404(course_id)
    course.is_published = not course.is_published
    db.session.commit()
    status = "published" if course.is_published else "unpublished"
    flash(f"Course '{course.title}' has been {status}.", "success")
    return redirect(url_for("admin.courses"))


@admin_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_course(course_id):
    """Delete a course."""
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash(f"Course '{course.title}' has been deleted.", "success")
    return redirect(url_for("admin.courses"))


@admin_bp.route("/instructors")
@login_required
@admin_required
def instructors():
    """Manage instructors."""
    instructors_list = User.query.filter_by(role="instructor").order_by(User.created_at.desc()).all()
    return render_template("admin/instructors.html", instructors=instructors_list)


@admin_bp.route("/reports")
@login_required
@admin_required
def reports():
    """Platform reports overview."""
    stats = AnalyticsService.get_admin_stats()
    courses = Course.query.all()
    reports_data = []
    for course in courses:
        report = AnalyticsService.get_course_report(course.id)
        if report:
            reports_data.append(report)
    return render_template("admin/reports.html", stats=stats, reports=reports_data)


@admin_bp.route("/reports/<int:course_id>")
@login_required
@admin_required
def course_report(course_id):
    """Detailed report for a specific course."""
    report = AnalyticsService.get_course_report(course_id)
    if not report:
        flash("Course not found.", "danger")
        return redirect(url_for("admin.reports"))
    return render_template("admin/course_report.html", report=report)
