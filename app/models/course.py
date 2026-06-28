"""Course and Lesson models."""

from datetime import datetime

from app.database import db


class Course(db.Model):
    """Course created by an instructor."""

    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    thumbnail = db.Column(db.String(255), nullable=True)
    category = db.Column(db.String(100), nullable=True)
    level = db.Column(db.Enum("beginner", "intermediate", "advanced", name="course_levels"), default="beginner")
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    instructor = db.relationship("User", back_populates="courses_taught")
    lessons = db.relationship("Lesson", back_populates="course", lazy="dynamic", cascade="all, delete-orphan", order_by="Lesson.order")
    enrollments = db.relationship("Enrollment", back_populates="course", lazy="dynamic", cascade="all, delete-orphan")
    assignments = db.relationship("Assignment", back_populates="course", lazy="dynamic", cascade="all, delete-orphan")
    quizzes = db.relationship("Quiz", back_populates="course", lazy="dynamic", cascade="all, delete-orphan")
    certificates = db.relationship("Certificate", back_populates="course", lazy="dynamic")

    @property
    def enrollment_count(self):
        return self.enrollments.count()

    @property
    def lesson_count(self):
        return self.lessons.count()

    def __repr__(self):
        return f"<Course {self.title}>"


class Lesson(db.Model):
    """Individual lesson within a course (video or PDF)."""

    __tablename__ = "lessons"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    content_type = db.Column(db.Enum("video", "pdf", "text", name="lesson_types"), nullable=False, default="video")
    content_url = db.Column(db.String(500), nullable=True)
    duration_minutes = db.Column(db.Integer, default=0)
    order = db.Column(db.Integer, default=0, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    course = db.relationship("Course", back_populates="lessons")
    progress_records = db.relationship("LessonProgress", back_populates="lesson", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Lesson {self.title}>"
