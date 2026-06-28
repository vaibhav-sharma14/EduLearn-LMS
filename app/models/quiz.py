"""Quiz models."""

from datetime import datetime

from app.database import db


class Quiz(db.Model):
    """Quiz attached to a course."""

    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    time_limit_minutes = db.Column(db.Integer, default=30)
    passing_score = db.Column(db.Float, default=60.0)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    course = db.relationship("Course", back_populates="quizzes")
    questions = db.relationship("QuizQuestion", back_populates="quiz", lazy="dynamic", cascade="all, delete-orphan", order_by="QuizQuestion.order")
    results = db.relationship("QuizResult", back_populates="quiz", lazy="dynamic", cascade="all, delete-orphan")

    @property
    def question_count(self):
        return self.questions.count()

    def __repr__(self):
        return f"<Quiz {self.title}>"


class QuizQuestion(db.Model):
    """Individual quiz question with multiple choice options."""

    __tablename__ = "quiz_questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=True)
    option_d = db.Column(db.String(500), nullable=True)
    correct_option = db.Column(db.Enum("a", "b", "c", "d", name="quiz_options"), nullable=False)
    points = db.Column(db.Integer, default=1, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)

    quiz = db.relationship("Quiz", back_populates="questions")

    def __repr__(self):
        return f"<QuizQuestion {self.id}>"
