"""Student dashboard and learning routes."""

import json
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for, send_from_directory, current_app
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
import os

from app.database import db
from app.models.course import Course, Lesson
from app.models.enrollment import Enrollment, LessonProgress
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.quiz import Quiz, QuizQuestion
from app.models.result import QuizResult, Certificate
from app.services.analytics_service import AnalyticsService
from app.services.course_service import CourseService
from app.services.file_service import FileService
from app.utils.decorators import student_required

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@login_required
@student_required
def dashboard():
    """Student dashboard with progress overview."""
    stats = AnalyticsService.get_student_stats(current_user.id)
    return render_template("student/dashboard.html", stats=stats)


@student_bp.route("/courses")
@login_required
@student_required
def browse_courses():
    """Browse available courses."""
    category = request.args.get("category", "")
    level = request.args.get("level", "")
    courses = CourseService.get_published_courses(
        category=category or None, level=level or None
    )

    enrolled_ids = {
        e.course_id
        for e in Enrollment.query.filter_by(student_id=current_user.id).all()
    }
    return render_template(
        "student/browse_courses.html",
        courses=courses,
        enrolled_ids=enrolled_ids,
        category=category,
        level=level,
    )


@student_bp.route("/courses/<int:course_id>")
@login_required
@student_required
def course_detail(course_id):
    """View course details."""
    course = Course.query.filter_by(id=course_id, is_published=True).first_or_404()
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first()
    return render_template(
        "student/course_detail.html", course=course, enrollment=enrollment
    )


@student_bp.route("/courses/<int:course_id>/enroll", methods=["POST"])
@login_required
@student_required
def enroll(course_id):
    """Enroll in a course."""
    enrollment, error = CourseService.enroll_student(current_user.id, course_id)
    if error:
        flash(error, "danger")
    else:
        flash("Successfully enrolled in the course!", "success")
    return redirect(url_for("student.course_detail", course_id=course_id))


@student_bp.route("/my-courses")
@login_required
@student_required
def my_courses():
    """List enrolled courses."""
    enrollments = (
        Enrollment.query.filter_by(student_id=current_user.id)
        .order_by(Enrollment.enrolled_at.desc())
        .all()
    )
    return render_template("student/my_courses.html", enrollments=enrollments)


@student_bp.route("/courses/<int:course_id>/learn")
@login_required
@student_required
def learn(course_id):
    """Course learning page with lessons."""
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    course = enrollment.course
    lessons = course.lessons.order_by(Lesson.order).all()

    completed_ids = {
        lp.lesson_id
        for lp in LessonProgress.query.filter_by(
            enrollment_id=enrollment.id, is_completed=True
        ).all()
    }
    return render_template(
        "student/learn.html",
        course=course,
        enrollment=enrollment,
        lessons=lessons,
        completed_ids=completed_ids,
    )


@student_bp.route("/courses/<int:course_id>/lessons/<int:lesson_id>")
@login_required
@student_required
def view_lesson(course_id, lesson_id):
    """View a single lesson."""
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course_id).first_or_404()
    lessons = enrollment.course.lessons.order_by(Lesson.order).all()

    completed_ids = {
        lp.lesson_id
        for lp in LessonProgress.query.filter_by(
            enrollment_id=enrollment.id, is_completed=True
        ).all()
    }
    return render_template(
        "student/lesson.html",
        course=enrollment.course,
        enrollment=enrollment,
        lesson=lesson,
        lessons=lessons,
        completed_ids=completed_ids,
    )


@student_bp.route("/courses/<int:course_id>/lessons/<int:lesson_id>/complete", methods=["POST"])
@login_required
@student_required
def complete_lesson(course_id, lesson_id):
    """Mark a lesson as completed."""
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    CourseService.mark_lesson_complete(enrollment.id, lesson_id)
    flash("Lesson marked as complete!", "success")
    return redirect(url_for("student.view_lesson", course_id=course_id, lesson_id=lesson_id))


@student_bp.route("/courses/<int:course_id>/assignments")
@login_required
@student_required
def assignments(course_id):
    """View course assignments."""
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    course_assignments = Assignment.query.filter_by(course_id=course_id).all()
    submissions = {
        s.assignment_id: s
        for s in AssignmentSubmission.query.filter_by(student_id=current_user.id).all()
    }
    return render_template(
        "student/assignments.html",
        course=enrollment.course,
        assignments=course_assignments,
        submissions=submissions,
    )


@student_bp.route("/assignments/<int:assignment_id>/submit", methods=["GET", "POST"])
@login_required
@student_required
def submit_assignment(assignment_id):
    """Submit an assignment."""
    assignment = Assignment.query.get_or_404(assignment_id)
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=assignment.course_id
    ).first_or_404()

    existing = AssignmentSubmission.query.filter_by(
        assignment_id=assignment_id, student_id=current_user.id
    ).first()

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        file_path = None

        upload = request.files.get("submission_file")
        if upload and upload.filename:
            file_path = FileService.save_assignment(upload)

        if existing:
            existing.content = content
            if file_path:
                existing.file_path = file_path
            existing.submitted_at = datetime.utcnow()
        else:
            submission = AssignmentSubmission(
                assignment_id=assignment_id,
                student_id=current_user.id,
                content=content,
                file_path=file_path,
            )
            db.session.add(submission)

        db.session.commit()
        flash("Assignment submitted successfully!", "success")
        return redirect(url_for("student.assignments", course_id=assignment.course_id))

    return render_template(
        "student/submit_assignment.html",
        assignment=assignment,
        existing=existing,
        course=enrollment.course,
    )


@student_bp.route("/courses/<int:course_id>/quizzes")
@login_required
@student_required
def quizzes(course_id):
    """List available quizzes for a course."""
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first_or_404()
    course_quizzes = Quiz.query.filter_by(course_id=course_id, is_published=True).all()
    results = {
        r.quiz_id: r
        for r in QuizResult.query.filter_by(student_id=current_user.id).all()
    }
    return render_template(
        "student/quizzes.html",
        course=enrollment.course,
        quizzes=course_quizzes,
        results=results,
    )


@student_bp.route("/quizzes/<int:quiz_id>/take", methods=["GET", "POST"])
@login_required
@student_required
def take_quiz(quiz_id):
    """Take a quiz."""
    quiz = Quiz.query.filter_by(id=quiz_id, is_published=True).first_or_404()
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id, course_id=quiz.course_id
    ).first_or_404()

    questions = quiz.questions.order_by(QuizQuestion.order).all()

    if request.method == "POST":
        answers = {}
        score = 0
        total_points = sum(q.points for q in questions)

        for q in questions:
            selected = request.form.get(f"question_{q.id}", "")
            answers[str(q.id)] = selected
            if selected == q.correct_option:
                score += q.points

        percentage = round((score / total_points) * 100, 1) if total_points > 0 else 0
        passed = percentage >= quiz.passing_score

        result = QuizResult(
            quiz_id=quiz.id,
            student_id=current_user.id,
            score=score,
            total_points=total_points,
            percentage=percentage,
            passed=passed,
            answers_json=json.dumps(answers),
        )
        db.session.add(result)
        db.session.commit()

        flash(
            f"Quiz completed! Score: {percentage}% — {'Passed' if passed else 'Failed'}",
            "success" if passed else "warning",
        )
        return redirect(url_for("student.quiz_result", result_id=result.id))

    return render_template(
        "student/take_quiz.html",
        quiz=quiz,
        questions=questions,
        course=enrollment.course,
    )


@student_bp.route("/quiz-results/<int:result_id>")
@login_required
@student_required
def quiz_result(result_id):
    """View quiz result."""
    result = QuizResult.query.filter_by(id=result_id, student_id=current_user.id).first_or_404()
    return render_template("student/quiz_result.html", result=result)


@student_bp.route("/progress")
@login_required
@student_required
def progress():
    """Track overall learning progress."""
    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    certificates = Certificate.query.filter_by(student_id=current_user.id).all()
    quiz_results = QuizResult.query.filter_by(student_id=current_user.id).order_by(QuizResult.taken_at.desc()).all()
    return render_template(
        "student/progress.html",
        enrollments=enrollments,
        certificates=certificates,
        quiz_results=quiz_results,
    )


@student_bp.route("/certificates")
@login_required
@student_required
def certificates():
    """View earned certificates."""
    certs = Certificate.query.filter_by(student_id=current_user.id).order_by(Certificate.issued_at.desc()).all()
    return render_template("student/certificates.html", certificates=certs)


@student_bp.route("/profile")
@login_required
@student_required
def profile():
    """Student profile page."""
    return render_template(
        "student/profile.html",
        user=current_user
    )


@student_bp.route("/uploads/<path:filename>")
@login_required
def serve_upload(filename):
    """Serve uploaded files to authenticated users."""
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)

@student_bp.route("/edit-profile", methods=["GET", "POST"])
@login_required
@student_required
def edit_profile():

    if request.method == "POST":

        current_user.first_name = request.form.get("first_name")
        current_user.last_name = request.form.get("last_name")
        current_user.email = request.form.get("email")
        current_user.bio = request.form.get("bio")

        avatar = request.files.get("avatar")

        if avatar and avatar.filename:

            filename = secure_filename(
                f"{current_user.id}_{avatar.filename}"
            )

            upload_folder = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                "profile_pictures"
            )

            os.makedirs(upload_folder, exist_ok=True)

            avatar.save(
                os.path.join(upload_folder, filename)
            )

            current_user.avatar = f"profile_pictures/{filename}"

        db.session.commit()

        flash(
            "Profile updated successfully!",
            "success"
        )

        return redirect(
            url_for("student.profile")
        )

    return render_template(
        "student/edit_profile.html"
    )