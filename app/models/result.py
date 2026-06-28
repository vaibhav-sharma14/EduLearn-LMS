"""Quiz results and certificate models."""

from datetime import datetime
import uuid

from app.database import db


class QuizResult(db.Model):
    """Student quiz attempt result."""

    __tablename__ = "quiz_results"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)
    total_points = db.Column(db.Float, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    passed = db.Column(db.Boolean, default=False, nullable=False)
    answers_json = db.Column(db.Text, nullable=True)
    taken_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    quiz = db.relationship("Quiz", back_populates="results")
    student = db.relationship("User", back_populates="quiz_results")

    def __repr__(self):
        return f"<QuizResult quiz={self.quiz_id} student={self.student_id} score={self.percentage}>"


class Certificate(db.Model):
    """Certificate issued upon course completion."""

    __tablename__ = "certificates"

    id = db.Column(db.Integer, primary_key=True)
    certificate_code = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    issued_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (db.UniqueConstraint("student_id", "course_id", name="unique_certificate"),)

    student = db.relationship("User", back_populates="certificates")
    course = db.relationship("Course", back_populates="certificates")

    def __repr__(self):
        return f"<Certificate {self.certificate_code}>"
