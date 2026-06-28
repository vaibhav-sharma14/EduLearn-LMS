"""Enrollment and progress tracking models."""

from datetime import datetime

from app.database import db


class Enrollment(db.Model):
    """Student enrollment in a course."""

    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    progress_percent = db.Column(db.Float, default=0.0, nullable=False)
    status = db.Column(
        db.Enum("active", "completed", "dropped", name="enrollment_status"),
        default="active",
        nullable=False,
    )

    __table_args__ = (db.UniqueConstraint("student_id", "course_id", name="unique_enrollment"),)

    student = db.relationship("User", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    lesson_progress = db.relationship("LessonProgress", back_populates="enrollment", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Enrollment student={self.student_id} course={self.course_id}>"


class LessonProgress(db.Model):
    """Tracks individual lesson completion for a student."""

    __tablename__ = "lesson_progress"

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey("enrollments.id"), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=False)
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    __table_args__ = (db.UniqueConstraint("enrollment_id", "lesson_id", name="unique_lesson_progress"),)

    enrollment = db.relationship("Enrollment", back_populates="lesson_progress")
    lesson = db.relationship("Lesson", back_populates="progress_records")

    def __repr__(self):
        return f"<LessonProgress enrollment={self.enrollment_id} lesson={self.lesson_id}>"
