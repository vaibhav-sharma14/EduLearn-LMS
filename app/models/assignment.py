"""Assignment models."""

from datetime import datetime

from app.database import db


class Assignment(db.Model):
    """Course assignment created by instructor."""

    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    due_date = db.Column(db.DateTime, nullable=True)
    max_score = db.Column(db.Integer, default=100, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    course = db.relationship("Course", back_populates="assignments")
    submissions = db.relationship("AssignmentSubmission", back_populates="assignment", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Assignment {self.title}>"


class AssignmentSubmission(db.Model):
    """Student submission for an assignment."""

    __tablename__ = "assignment_submissions"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    content = db.Column(db.Text, nullable=True)
    file_path = db.Column(db.String(500), nullable=True)
    score = db.Column(db.Float, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    graded_at = db.Column(db.DateTime, nullable=True)

    __table_args__ = (db.UniqueConstraint("assignment_id", "student_id", name="unique_submission"),)

    assignment = db.relationship("Assignment", back_populates="submissions")
    student = db.relationship("User", back_populates="assignment_submissions")

    def __repr__(self):
        return f"<AssignmentSubmission assignment={self.assignment_id} student={self.student_id}>"
