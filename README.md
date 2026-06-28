# EduLearn LMS

A production-ready **Learning Management System** built with Flask, SQLAlchemy, MySQL, and Bootstrap 5.

## Features

- **Authentication** — Registration, login, logout, password hashing, session management
- **Role-Based Access** — Admin, Instructor, and Student dashboards
- **Course Management** — Create courses, upload videos/PDFs, publish/unpublish
- **Assignments** — Create, submit, and grade assignments
- **Quizzes** — Multiple-choice quizzes with instant scoring
- **Progress Tracking** — Lesson completion, enrollment progress, certificates
- **Analytics** — Admin and instructor reporting dashboards
- **Security** — CSRF protection, Werkzeug password hashing, file upload validation

---

## Project Structure

```
LMS Project/
├── app/
│   ├── __init__.py          # Application factory
│   ├── routes/              # Flask Blueprints (auth, admin, instructor, student)
│   ├── models/              # SQLAlchemy ORM models
│   ├── database/            # Database extension
│   ├── services/            # Business logic layer
│   ├── utils/               # Decorators, validators
│   ├── static/              # CSS, JS, images
│   └── templates/           # Jinja2 templates
├── uploads/                 # User-uploaded files
├── config.py                # Configuration (loads .env)
├── run.py                   # Application entry point
├── seed_data.py             # Database seed script
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variable template
└── DATABASE_SCHEMA.md       # Database schema documentation
```

---

## Prerequisites

- Python 3.10+
- MySQL 8.0+ (or MariaDB 10.5+)
- pip (Python package manager)

---

## MySQL Setup

Open MySQL command line or MySQL Workbench and run:

```sql
-- Create the database
CREATE DATABASE lms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create a dedicated user (recommended)
CREATE USER 'lms_user'@'localhost' IDENTIFIED BY 'your_secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON lms_db.* TO 'lms_user'@'localhost';
FLUSH PRIVILEGES;

-- Verify
USE lms_db;
SHOW TABLES;
```

**Connection string format:**
```
mysql+pymysql://lms_user:your_secure_password@localhost:3306/lms_db
```

---

## Virtual Environment Setup

### Windows (PowerShell)

```powershell
# Navigate to project directory
cd "C:\Users\VAIBHAV\Desktop\LMS Project"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Windows (CMD)

```cmd
cd "C:\Users\VAIBHAV\Desktop\LMS Project"
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

### Linux / macOS

```bash
cd /path/to/LMS\ Project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Installation Guide

### Step 1: Clone or download the project

```powershell
cd "C:\Users\VAIBHAV\Desktop\LMS Project"
```

### Step 2: Create and activate virtual environment

(See commands above)

### Step 3: Install Python packages

```powershell
pip install -r requirements.txt
```

### Step 4: Configure environment variables

```powershell
# Copy the example file
copy .env.example .env
```

Edit `.env` with your settings:

```env
FLASK_ENV=development
SECRET_KEY=your-super-secret-key-change-this
DATABASE_URL=mysql+pymysql://lms_user:your_secure_password@localhost:3306/lms_db
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

### Step 5: Create MySQL database

Run the MySQL setup commands from the section above.

### Step 6: Initialize database and seed sample data

```powershell
python seed_data.py
```

This creates all tables and populates sample users, courses, lessons, quizzes, and enrollments.

### Step 7: Run the application

```powershell
python run.py
```

Open your browser at: **http://127.0.0.1:5000**

---

## Run Commands

| Command | Description |
|---------|-------------|
| `python run.py` | Start development server |
| `python seed_data.py` | Create tables + seed sample data |
| `flask --app run:app run` | Alternative Flask CLI run |

### Production (with Gunicorn — optional)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "run:app"
```

---

## Sample Test Data / Login Credentials

After running `seed_data.py`:

| Role       | Username   | Password        |
|------------|------------|-----------------|
| Admin      | `admin`    | `Admin@123`     |
| Instructor | `jsmith`   | `Instructor@123`|
| Instructor | `mjones`   | `Instructor@123`|
| Student    | `alice`    | `Student@123`   |
| Student    | `bob`      | `Student@123`   |
| Student    | `carol`    | `Student@123`   |

### Sample Courses

1. **Python Programming Masterclass** — 4 lessons, 1 assignment, 1 quiz
2. **Web Development with Flask** — 3 lessons, 1 assignment, 1 quiz
3. **Data Science Fundamentals** — 3 lessons

Students `alice`, `bob`, and `carol` are pre-enrolled in courses 1 and 2.

---

## User Roles & Dashboards

| Role | URL Prefix | Capabilities |
|------|-----------|--------------|
| Admin | `/admin` | Manage users, courses, instructors, view reports |
| Instructor | `/instructor` | Create courses, upload content, assignments, quizzes, track students |
| Student | `/student` | Browse/enroll courses, watch lessons, submit assignments, take quizzes |

---

## Security Features

- **Password Hashing** — Werkzeug `generate_password_hash` / `check_password_hash`
- **CSRF Protection** — Flask-WTF CSRF tokens on all forms
- **SQL Injection Prevention** — SQLAlchemy ORM parameterized queries
- **File Upload Validation** — Extension whitelist, secure filenames
- **Role-Based Route Protection** — Custom `@role_required` decorators
- **Session Management** — Flask-Login with configurable session lifetime

---

## API Routes Overview

| Blueprint | Prefix | Key Routes |
|-----------|--------|------------|
| main | `/` | Home, dashboard redirect |
| auth | `/auth` | Login, register, logout |
| admin | `/admin` | Users, courses, reports |
| instructor | `/instructor` | Course CRUD, lessons, assignments, quizzes |
| student | `/student` | Browse, enroll, learn, submit, quiz |

---

## Troubleshooting

**MySQL connection error:**
- Verify MySQL service is running
- Check `DATABASE_URL` in `.env`
- Ensure the database and user exist with correct privileges

**ModuleNotFoundError:**
- Activate virtual environment: `.\venv\Scripts\Activate.ps1`
- Reinstall: `pip install -r requirements.txt`

**CSRF token missing:**
- Ensure forms include `{{ csrf_token() }}` hidden input
- Check `SECRET_KEY` is set in `.env`

**Upload errors:**
- Ensure `uploads/` directory exists (created automatically on startup)
- Check file size is under 100 MB

---

## License

MIT License — free to use for educational and commercial projects.
