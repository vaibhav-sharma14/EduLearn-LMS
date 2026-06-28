"""Model package — import all models for SQLAlchemy discovery."""

from app.models.user import User
from app.models.course import Course, Lesson
from app.models.enrollment import Enrollment, LessonProgress
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.quiz import Quiz, QuizQuestion
from app.models.result import QuizResult, Certificate

__all__ = [
    "User",
    "Course",
    "Lesson",
    "Enrollment",
    "LessonProgress",
    "Assignment",
    "AssignmentSubmission",
    "Quiz",
    "QuizQuestion",
    "QuizResult",
    "Certificate",
]
