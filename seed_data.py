"""
Database initialization and sample data seeding script.

Usage:
    python seed_data.py
"""

from datetime import datetime, timedelta

from app import create_app
from app.database import db
from app.models import (
    User, Course, Lesson, Enrollment, Assignment,
    Quiz, QuizQuestion, LessonProgress, Certificate,
)


def seed():
    """Create tables and populate sample data."""
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created.")

        if User.query.filter_by(username="admin").first():
            print("Sample data already exists. Skipping seed.")
            return

        # --- Users ---
        admin = User(
            username="admin",
            email="admin@edulearn.com",
            first_name="System",
            last_name="Admin",
            role="admin",
        )
        admin.set_password("Admin@123")

        instructor1 = User(
            username="jsmith",
            email="john.smith@edulearn.com",
            first_name="John",
            last_name="Smith",
            role="instructor",
            bio="Senior software engineer with 10+ years of teaching experience.",
        )
        instructor1.set_password("Instructor@123")

        instructor2 = User(
            username="mjones",
            email="maria.jones@edulearn.com",
            first_name="Maria",
            last_name="Jones",
            role="instructor",
            bio="Data science expert and published author.",
        )
        instructor2.set_password("Instructor@123")

        students = []
        for i, (uname, fname, lname, email) in enumerate([
            ("alice", "Alice", "Johnson", "alice@student.com"),
            ("bob", "Bob", "Williams", "bob@student.com"),
            ("carol", "Carol", "Davis", "carol@student.com"),
        ], 1):
            s = User(username=uname, email=email, first_name=fname, last_name=lname, role="student")
            s.set_password("Student@123")
            students.append(s)

        db.session.add_all([admin, instructor1, instructor2] + students)
        db.session.commit()
        print("Users created.")

        # --- Courses ---
        course1 = Course(
            title="Python Programming Masterclass",
            slug="python-programming-masterclass",
            description="Learn Python from scratch to advanced topics including OOP, file handling, and web scraping.",
            category="Programming",
            level="beginner",
            is_published=True,
            instructor_id=instructor1.id,
        )
        course2 = Course(
            title="Web Development with Flask",
            slug="web-development-with-flask",
            description="Build modern web applications using Flask, SQLAlchemy, and Bootstrap.",
            category="Web Development",
            level="intermediate",
            is_published=True,
            instructor_id=instructor1.id,
        )
        course3 = Course(
            title="Data Science Fundamentals",
            slug="data-science-fundamentals",
            description="Introduction to data analysis, visualization, and machine learning with Python.",
            category="Data Science",
            level="beginner",
            is_published=True,
            instructor_id=instructor2.id,
        )
        db.session.add_all([course1, course2, course3])
        db.session.commit()
        print("Courses created.")

        # --- Lessons ---
        lessons_data = [
            (course1, "Introduction to Python", "video", 15, 1),
            (course1, "Variables and Data Types", "video", 20, 2),
            (course1, "Control Flow and Loops", "video", 25, 3),
            (course1, "Functions and Modules", "pdf", 30, 4),
            (course2, "Flask Setup and Configuration", "video", 20, 1),
            (course2, "Routing and Blueprints", "video", 25, 2),
            (course2, "Database Integration", "pdf", 30, 3),
            (course3, "Introduction to Data Science", "video", 20, 1),
            (course3, "Pandas and NumPy Basics", "video", 30, 2),
            (course3, "Data Visualization", "pdf", 25, 3),
        ]
        for course, title, ctype, duration, order in lessons_data:
            db.session.add(Lesson(
                title=title,
                description=f"Learn about {title.lower()}.",
                content_type=ctype,
                duration_minutes=duration,
                order=order,
                course_id=course.id,
            ))
        db.session.commit()
        print("Lessons created.")

        # --- Enrollments ---
        enrollments = []
        for student in students:
            for course in [course1, course2]:
                e = Enrollment(student_id=student.id, course_id=course.id, progress_percent=33.3)
                enrollments.append(e)
        db.session.add_all(enrollments)
        db.session.commit()
        print("Enrollments created.")

        # --- Assignments ---
        assign1 = Assignment(
            title="Python Basics Exercise",
            description="Write a Python program that reads user input and performs basic calculations.",
            due_date=datetime.utcnow() + timedelta(days=14),
            max_score=100,
            course_id=course1.id,
        )
        assign2 = Assignment(
            title="Build a REST API",
            description="Create a simple REST API using Flask with CRUD operations.",
            due_date=datetime.utcnow() + timedelta(days=21),
            max_score=100,
            course_id=course2.id,
        )
        db.session.add_all([assign1, assign2])
        db.session.commit()
        print("Assignments created.")

        # --- Quizzes ---
        quiz1 = Quiz(
            title="Python Fundamentals Quiz",
            description="Test your knowledge of Python basics.",
            time_limit_minutes=20,
            passing_score=60.0,
            course_id=course1.id,
            is_published=True,
        )
        quiz2 = Quiz(
            title="Flask Concepts Quiz",
            description="Quiz on Flask routing, templates, and blueprints.",
            time_limit_minutes=15,
            passing_score=70.0,
            course_id=course2.id,
            is_published=True,
        )
        db.session.add_all([quiz1, quiz2])
        db.session.commit()

        # Quiz questions for quiz1
        q_data = [
            (quiz1, "What is the output of print(2 ** 3)?", "6", "8", "9", "5", "b"),
            (quiz1, "Which keyword defines a function in Python?", "func", "def", "function", "fn", "b"),
            (quiz1, "What type is the value True?", "string", "integer", "boolean", "float", "c"),
            (quiz2, "What is a Flask Blueprint?", "A template", "A modular route group", "A database model", "A CSS framework", "b"),
            (quiz2, "Which extension handles CSRF in Flask?", "Flask-Login", "Flask-WTF", "Flask-Mail", "Flask-CORS", "b"),
        ]
        for quiz, text, a, b, c, d, correct in q_data:
            db.session.add(QuizQuestion(
                quiz_id=quiz.id,
                question_text=text,
                option_a=a, option_b=b, option_c=c, option_d=d,
                correct_option=correct,
                order=1,
            ))
        db.session.commit()
        print("Quizzes and questions created.")

        print("\n=== Sample Data Seeded Successfully ===")
        print("\nLogin Credentials:")
        print("  Admin:      admin / Admin@123")
        print("  Instructor: jsmith / Instructor@123")
        print("  Instructor: mjones / Instructor@123")
        print("  Student:    alice / Student@123")
        print("  Student:    bob / Student@123")
        print("  Student:    carol / Student@123")


if __name__ == "__main__":
    seed()
