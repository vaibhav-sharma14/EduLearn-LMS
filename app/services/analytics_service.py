"""Analytics and reporting service."""

from sqlalchemy import func

from app.database import db
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.assignment import AssignmentSubmission
from app.models.quiz import Quiz
from app.models.result import QuizResult, Certificate


class AnalyticsService:
    """Aggregated statistics for dashboards."""

    @staticmethod
    def get_admin_stats():
        """Return platform-wide statistics for admin dashboard."""
        return {
            "total_users": User.query.count(),
            "total_students": User.query.filter_by(role="student").count(),
            "total_instructors": User.query.filter_by(role="instructor").count(),
            "total_courses": Course.query.count(),
            "published_courses": Course.query.filter_by(is_published=True).count(),
            "total_enrollments": Enrollment.query.count(),
            "total_certificates": Certificate.query.count(),
            "recent_users": User.query.order_by(User.created_at.desc()).limit(5).all(),
            "top_courses": (
                db.session.query(Course, func.count(Enrollment.id).label("enroll_count"))
                .outerjoin(Enrollment)
                .group_by(Course.id)
                .order_by(func.count(Enrollment.id).desc())
                .limit(5)
                .all()
            ),
        }

    @staticmethod
    def get_instructor_stats(instructor_id):
        """Return statistics for an instructor's courses."""
        courses = Course.query.filter_by(instructor_id=instructor_id).all()
        course_ids = [c.id for c in courses]
        total_enrollments = (
            Enrollment.query.filter(Enrollment.course_id.in_(course_ids)).count()
            if course_ids
            else 0
        )
        return {
            "total_courses": len(courses),
            "published_courses": sum(1 for c in courses if c.is_published),
            "total_enrollments": total_enrollments,
            "total_assignments": sum(c.assignments.count() for c in courses),
            "total_quizzes": sum(c.quizzes.count() for c in courses),
            "courses": courses,
        }

    @staticmethod
    def get_student_stats(student_id):
        """Return statistics for a student."""
        enrollments = Enrollment.query.filter_by(student_id=student_id).all()
        completed = sum(1 for e in enrollments if e.status == "completed")
        certificates = Certificate.query.filter_by(student_id=student_id).count()
        quiz_results = QuizResult.query.filter_by(student_id=student_id).all()
        avg_quiz_score = (
            sum(r.percentage for r in quiz_results) / len(quiz_results) if quiz_results else 0
        )
        return {
            "total_enrollments": len(enrollments),
            "completed_courses": completed,
            "active_courses": sum(1 for e in enrollments if e.status == "active"),
            "certificates": certificates,
            "avg_quiz_score": round(avg_quiz_score, 1),
            "recent_enrollments": enrollments[:5],
        }

    @staticmethod
    def get_course_report(course_id):
        """Detailed report for a single course."""
        course = Course.query.get(course_id)
        if not course:
            return None

        enrollments = Enrollment.query.filter_by(course_id=course_id).all()
        from app.models.assignment import Assignment

        submissions = (
            AssignmentSubmission.query.join(Assignment)
            .filter(Assignment.course_id == course_id)
            .all()
        )

        return {
            "course": course,
            "enrollment_count": len(enrollments),
            "completion_rate": (
                round(sum(1 for e in enrollments if e.status == "completed") / len(enrollments) * 100, 1)
                if enrollments
                else 0
            ),
            "avg_progress": (
                round(sum(e.progress_percent for e in enrollments) / len(enrollments), 1)
                if enrollments
                else 0
            ),
            "submissions_count": len(submissions),
            "students": [e.student for e in enrollments],
        }
