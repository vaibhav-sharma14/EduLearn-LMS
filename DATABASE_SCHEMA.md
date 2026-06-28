# EduLearn LMS — Database Schema

This document describes the MySQL database schema for the Learning Management System.

## Entity Relationship Overview

```
users ──┬── courses (instructor_id)
        ├── enrollments (student_id)
        ├── assignment_submissions (student_id)
        ├── quiz_results (student_id)
        └── certificates (student_id)

courses ──┬── lessons
          ├── enrollments
          ├── assignments
          ├── quizzes
          └── certificates

enrollments ─── lesson_progress

assignments ─── assignment_submissions

quizzes ──┬── quiz_questions
          └── quiz_results
```

---

## Tables

### users
| Column         | Type          | Constraints              |
|----------------|---------------|--------------------------|
| id             | INT           | PRIMARY KEY, AUTO_INCREMENT |
| username       | VARCHAR(80)   | UNIQUE, NOT NULL, INDEX  |
| email          | VARCHAR(120)  | UNIQUE, NOT NULL, INDEX  |
| password_hash  | VARCHAR(256)  | NOT NULL                 |
| first_name     | VARCHAR(80)   | NOT NULL                 |
| last_name      | VARCHAR(80)   | NOT NULL                 |
| role           | ENUM          | admin, instructor, student |
| is_active      | BOOLEAN       | DEFAULT TRUE             |
| avatar         | VARCHAR(255)  | NULL                     |
| bio            | TEXT          | NULL                     |
| created_at     | DATETIME      | NOT NULL                 |
| updated_at     | DATETIME      |                          |

### courses
| Column         | Type          | Constraints              |
|----------------|---------------|--------------------------|
| id             | INT           | PRIMARY KEY              |
| title          | VARCHAR(200)  | NOT NULL                 |
| slug           | VARCHAR(220)  | UNIQUE, NOT NULL, INDEX  |
| description    | TEXT          |                          |
| thumbnail      | VARCHAR(255)  |                          |
| category       | VARCHAR(100)  |                          |
| level          | ENUM          | beginner, intermediate, advanced |
| is_published   | BOOLEAN       | DEFAULT FALSE            |
| instructor_id  | INT           | FK → users.id            |
| created_at     | DATETIME      | NOT NULL                 |
| updated_at     | DATETIME      |                          |

### lessons
| Column           | Type          | Constraints            |
|------------------|---------------|------------------------|
| id               | INT           | PRIMARY KEY            |
| title            | VARCHAR(200)  | NOT NULL               |
| description      | TEXT          |                        |
| content_type     | ENUM          | video, pdf, text       |
| content_url      | VARCHAR(500)  |                        |
| duration_minutes | INT           | DEFAULT 0              |
| order            | INT           | NOT NULL               |
| course_id        | INT           | FK → courses.id        |
| created_at       | DATETIME      | NOT NULL               |

### enrollments
| Column           | Type          | Constraints            |
|------------------|---------------|------------------------|
| id               | INT           | PRIMARY KEY            |
| student_id       | INT           | FK → users.id          |
| course_id        | INT           | FK → courses.id        |
| enrolled_at      | DATETIME      | NOT NULL               |
| completed_at     | DATETIME      | NULL                   |
| progress_percent | FLOAT         | DEFAULT 0.0            |
| status           | ENUM          | active, completed, dropped |
| UNIQUE           |               | (student_id, course_id)|

### lesson_progress
| Column         | Type          | Constraints              |
|----------------|---------------|--------------------------|
| id             | INT           | PRIMARY KEY              |
| enrollment_id  | INT           | FK → enrollments.id      |
| lesson_id      | INT           | FK → lessons.id          |
| is_completed   | BOOLEAN       | DEFAULT FALSE            |
| completed_at   | DATETIME      | NULL                     |
| UNIQUE         |               | (enrollment_id, lesson_id)|

### assignments
| Column       | Type          | Constraints              |
|--------------|---------------|--------------------------|
| id           | INT           | PRIMARY KEY              |
| title        | VARCHAR(200)  | NOT NULL                 |
| description  | TEXT          |                          |
| due_date     | DATETIME      | NULL                     |
| max_score    | INT           | DEFAULT 100              |
| course_id    | INT           | FK → courses.id          |
| created_at   | DATETIME      | NOT NULL                 |

### assignment_submissions
| Column         | Type          | Constraints              |
|----------------|---------------|--------------------------|
| id             | INT           | PRIMARY KEY              |
| assignment_id  | INT           | FK → assignments.id      |
| student_id     | INT           | FK → users.id            |
| content        | TEXT          |                          |
| file_path      | VARCHAR(500)  |                          |
| score          | FLOAT         | NULL                     |
| feedback       | TEXT          |                          |
| submitted_at   | DATETIME      | NOT NULL                 |
| graded_at      | DATETIME      | NULL                     |
| UNIQUE         |               | (assignment_id, student_id)|

### quizzes
| Column              | Type          | Constraints           |
|---------------------|---------------|-----------------------|
| id                  | INT           | PRIMARY KEY           |
| title               | VARCHAR(200)  | NOT NULL              |
| description         | TEXT          |                       |
| time_limit_minutes  | INT           | DEFAULT 30            |
| passing_score       | FLOAT         | DEFAULT 60.0          |
| course_id           | INT           | FK → courses.id       |
| is_published        | BOOLEAN       | DEFAULT FALSE         |
| created_at          | DATETIME      | NOT NULL              |

### quiz_questions
| Column         | Type          | Constraints              |
|----------------|---------------|--------------------------|
| id             | INT           | PRIMARY KEY              |
| quiz_id        | INT           | FK → quizzes.id          |
| question_text  | TEXT          | NOT NULL                 |
| option_a       | VARCHAR(500)  | NOT NULL                 |
| option_b       | VARCHAR(500)  | NOT NULL                 |
| option_c       | VARCHAR(500)  | NULL                     |
| option_d       | VARCHAR(500)  | NULL                     |
| correct_option | ENUM          | a, b, c, d               |
| points         | INT           | DEFAULT 1                |
| order          | INT           | NOT NULL                 |

### quiz_results
| Column       | Type          | Constraints              |
|--------------|---------------|--------------------------|
| id           | INT           | PRIMARY KEY              |
| quiz_id      | INT           | FK → quizzes.id          |
| student_id   | INT           | FK → users.id            |
| score        | FLOAT         | NOT NULL                 |
| total_points | FLOAT         | NOT NULL                 |
| percentage   | FLOAT         | NOT NULL                 |
| passed       | BOOLEAN       | DEFAULT FALSE            |
| answers_json | TEXT          |                          |
| taken_at     | DATETIME      | NOT NULL                 |

### certificates
| Column           | Type          | Constraints              |
|------------------|---------------|--------------------------|
| id               | INT           | PRIMARY KEY              |
| certificate_code | VARCHAR(36)   | UNIQUE, NOT NULL         |
| student_id       | INT           | FK → users.id            |
| course_id        | INT           | FK → courses.id          |
| issued_at        | DATETIME      | NOT NULL                 |
| UNIQUE           |               | (student_id, course_id)  |
