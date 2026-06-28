"""Course-related business logic."""

from datetime import datetime

from app.database import db
from app.models.course import Course, Lesson
from app.models.enrollment import Enrollment, LessonProgress
from app.models.result import Certificate


class CourseService:
    """Service layer for course operations."""

    @staticmethod
    def get_published_courses(category=None, level=None):
        """Return all published courses with optional filters."""
        query = Course.query.filter_by(is_published=True)
        if category:
            query = query.filter_by(category=category)
        if level:
            query = query.filter_by(level=level)
        return query.order_by(Course.created_at.desc()).all()

    @staticmethod
    def enroll_student(student_id, course_id):
        """Enroll a student in a course. Returns (enrollment, error_message)."""
        course = Course.query.get(course_id)
        if not course or not course.is_published:
            return None, "Course not found or not available."

        existing = Enrollment.query.filter_by(student_id=student_id, course_id=course_id).first()
        if existing:
            return None, "You are already enrolled in this course."

        enrollment = Enrollment(student_id=student_id, course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        return enrollment, None

    @staticmethod
    def mark_lesson_complete(enrollment_id, lesson_id):
        """Mark a lesson as completed and update enrollment progress."""
        enrollment = Enrollment.query.get(enrollment_id)
        lesson = Lesson.query.get(lesson_id)
        if not enrollment or not lesson:
            return False

        progress = LessonProgress.query.filter_by(
            enrollment_id=enrollment_id, lesson_id=lesson_id
        ).first()

        if not progress:
            progress = LessonProgress(
                enrollment_id=enrollment_id,
                lesson_id=lesson_id,
                is_completed=True,
                completed_at=datetime.utcnow(),
            )
            db.session.add(progress)
        elif not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = datetime.utcnow()

        # Recalculate progress percentage
        total_lessons = enrollment.course.lessons.count()
        if total_lessons > 0:
            completed = LessonProgress.query.filter_by(
                enrollment_id=enrollment_id, is_completed=True
            ).count()
            enrollment.progress_percent = round((completed / total_lessons) * 100, 1)

            if enrollment.progress_percent >= 100 and enrollment.status != "completed":
                enrollment.status = "completed"
                enrollment.completed_at = datetime.utcnow()
                CourseService._issue_certificate(enrollment)

        db.session.commit()
        return True

    @staticmethod
    def _issue_certificate(enrollment):
        """Issue a certificate when course is completed."""
        existing = Certificate.query.filter_by(
            student_id=enrollment.student_id, course_id=enrollment.course_id
        ).first()
        if not existing:
            cert = Certificate(student_id=enrollment.student_id, course_id=enrollment.course_id)
            db.session.add(cert)
