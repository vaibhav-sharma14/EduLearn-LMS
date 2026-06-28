"""Instructor dashboard and course management routes."""

import json
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.database import db
from app.models.course import Course, Lesson
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.quiz import Quiz, QuizQuestion
from app.models.enrollment import Enrollment
from app.services.analytics_service import AnalyticsService
from app.services.file_service import FileService
from app.utils.decorators import instructor_required
from app.utils.validators import slugify

instructor_bp = Blueprint("instructor", __name__)


def _get_instructor_course(course_id):
    """Get course owned by current instructor."""
    return Course.query.filter_by(id=course_id, instructor_id=current_user.id).first_or_404()


@instructor_bp.route("/dashboard")
@login_required
@instructor_required
def dashboard():
    """Instructor analytics dashboard."""
    stats = AnalyticsService.get_instructor_stats(current_user.id)
    return render_template("instructor/dashboard.html", stats=stats)


@instructor_bp.route("/courses")
@login_required
@instructor_required
def courses():
    """List instructor's courses."""
    my_courses = Course.query.filter_by(instructor_id=current_user.id).order_by(Course.created_at.desc()).all()
    return render_template("instructor/courses.html", courses=my_courses)


@instructor_bp.route("/courses/create", methods=["GET", "POST"])
@login_required
@instructor_required
def create_course():
    """Create a new course."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        level = request.form.get("level", "beginner")

        if not title:
            flash("Course title is required.", "danger")
            return render_template("instructor/create_course.html")

        slug = slugify(title)
        # Ensure unique slug
        base_slug = slug
        counter = 1
        while Course.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1

        course = Course(
            title=title,
            slug=slug,
            description=description,
            category=category,
            level=level,
            instructor_id=current_user.id,
        )

        thumbnail = request.files.get("thumbnail")
        if thumbnail and thumbnail.filename:
            path = FileService.save_image(thumbnail)
            if path:
                course.thumbnail = path

        db.session.add(course)
        db.session.commit()
        flash(f"Course '{title}' created successfully.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template("instructor/create_course.html")


@instructor_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
@instructor_required
def edit_course(course_id):
    """Edit course details."""
    course = _get_instructor_course(course_id)

    if request.method == "POST":
        course.title = request.form.get("title", course.title).strip()
        course.description = request.form.get("description", "").strip()
        course.category = request.form.get("category", "").strip()
        course.level = request.form.get("level", course.level)
        course.is_published = "is_published" in request.form

        thumbnail = request.files.get("thumbnail")
        if thumbnail and thumbnail.filename:
            path = FileService.save_image(thumbnail)
            if path:
                course.thumbnail = path

        db.session.commit()
        flash("Course updated successfully.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template("instructor/edit_course.html", course=course)


@instructor_bp.route("/courses/<int:course_id>/lessons/add", methods=["GET", "POST"])
@login_required
@instructor_required
def add_lesson(course_id):
    """Add a lesson (video or PDF) to a course."""
    course = _get_instructor_course(course_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        content_type = request.form.get("content_type", "video")
        duration = request.form.get("duration_minutes", 0, type=int)
        order = request.form.get("order", 0, type=int)

        if not title:
            flash("Lesson title is required.", "danger")
            return render_template("instructor/add_lesson.html", course=course)

        lesson = Lesson(
            title=title,
            description=description,
            content_type=content_type,
            duration_minutes=duration,
            order=order,
            course_id=course.id,
        )

        content_file = request.files.get("content_file")
        if content_file and content_file.filename:
            if content_type == "video":
                path = FileService.save_video(content_file)
            else:
                path = FileService.save_document(content_file)
            if path:
                lesson.content_url = path
            else:
                flash("Invalid file type.", "danger")
                return render_template("instructor/add_lesson.html", course=course)

        db.session.add(lesson)
        db.session.commit()
        flash(f"Lesson '{title}' added.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    next_order = course.lessons.count() + 1
    return render_template("instructor/add_lesson.html", course=course, next_order=next_order)


@instructor_bp.route("/courses/<int:course_id>/lessons/<int:lesson_id>/delete", methods=["POST"])
@login_required
@instructor_required
def delete_lesson(course_id, lesson_id):
    """Delete a lesson."""
    course = _get_instructor_course(course_id)
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    db.session.delete(lesson)
    db.session.commit()
    flash("Lesson deleted.", "success")
    return redirect(url_for("instructor.edit_course", course_id=course.id))


@instructor_bp.route("/courses/<int:course_id>/assignments/add", methods=["GET", "POST"])
@login_required
@instructor_required
def add_assignment(course_id):
    """Create an assignment."""
    course = _get_instructor_course(course_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        due_date_str = request.form.get("due_date", "")
        max_score = request.form.get("max_score", 100, type=int)

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%dT%H:%M")
            except ValueError:
                pass

        assignment = Assignment(
            title=title,
            description=description,
            due_date=due_date,
            max_score=max_score,
            course_id=course.id,
        )
        db.session.add(assignment)
        db.session.commit()
        flash(f"Assignment '{title}' created.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template("instructor/add_assignment.html", course=course)


@instructor_bp.route("/assignments/<int:assignment_id>/submissions")
@login_required
@instructor_required
def view_submissions(assignment_id):
    """View and grade assignment submissions."""
    assignment = Assignment.query.get_or_404(assignment_id)
    _get_instructor_course(assignment.course_id)
    submissions = AssignmentSubmission.query.filter_by(assignment_id=assignment_id).all()
    return render_template("instructor/submissions.html", assignment=assignment, submissions=submissions)


@instructor_bp.route("/submissions/<int:submission_id>/grade", methods=["POST"])
@login_required
@instructor_required
def grade_submission(submission_id):
    """Grade a student submission."""
    submission = AssignmentSubmission.query.get_or_404(submission_id)
    _get_instructor_course(submission.assignment.course_id)

    score = request.form.get("score", type=float)
    feedback = request.form.get("feedback", "").strip()

    submission.score = score
    submission.feedback = feedback
    submission.graded_at = datetime.utcnow()
    db.session.commit()
    flash("Submission graded.", "success")
    return redirect(url_for("instructor.view_submissions", assignment_id=submission.assignment_id))


@instructor_bp.route("/courses/<int:course_id>/quizzes/add", methods=["GET", "POST"])
@login_required
@instructor_required
def add_quiz(course_id):
    """Create a quiz."""
    course = _get_instructor_course(course_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        time_limit = request.form.get("time_limit_minutes", 30, type=int)
        passing_score = request.form.get("passing_score", 60.0, type=float)

        quiz = Quiz(
            title=title,
            description=description,
            time_limit_minutes=time_limit,
            passing_score=passing_score,
            course_id=course.id,
        )
        db.session.add(quiz)
        db.session.commit()
        flash(f"Quiz '{title}' created. Add questions next.", "success")
        return redirect(url_for("instructor.add_quiz_questions", course_id=course.id, quiz_id=quiz.id))

    return render_template("instructor/add_quiz.html", course=course)


@instructor_bp.route("/courses/<int:course_id>/quizzes/<int:quiz_id>/questions", methods=["GET", "POST"])
@login_required
@instructor_required
def add_quiz_questions(course_id, quiz_id):
    """Add questions to a quiz."""
    course = _get_instructor_course(course_id)
    quiz = Quiz.query.filter_by(id=quiz_id, course_id=course.id).first_or_404()

    if request.method == "POST":
        question = QuizQuestion(
            quiz_id=quiz.id,
            question_text=request.form.get("question_text", "").strip(),
            option_a=request.form.get("option_a", "").strip(),
            option_b=request.form.get("option_b", "").strip(),
            option_c=request.form.get("option_c", "").strip() or None,
            option_d=request.form.get("option_d", "").strip() or None,
            correct_option=request.form.get("correct_option", "a"),
            points=request.form.get("points", 1, type=int),
            order=quiz.questions.count() + 1,
        )
        db.session.add(question)
        db.session.commit()
        flash("Question added.", "success")

        if "publish" in request.form:
            quiz.is_published = True
            db.session.commit()
            flash("Quiz published!", "success")
            return redirect(url_for("instructor.edit_course", course_id=course.id))

        return redirect(url_for("instructor.add_quiz_questions", course_id=course.id, quiz_id=quiz.id))

    questions = quiz.questions.all()
    return render_template("instructor/add_quiz_questions.html", course=course, quiz=quiz, questions=questions)


@instructor_bp.route("/courses/<int:course_id>/students")
@login_required
@instructor_required
def track_students(course_id):
    """Track enrolled students and their progress."""
    course = _get_instructor_course(course_id)
    enrollments = Enrollment.query.filter_by(course_id=course.id).all()
    return render_template("instructor/students.html", course=course, enrollments=enrollments)
