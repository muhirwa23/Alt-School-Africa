# Course Enrollment Platform

A secure, database-backed RESTful API built with **FastAPI** for managing course enrollments. Implements JWT authentication, role-based access control (RBAC), and comprehensive business rules.
<img width="1821" height="822" alt="image" src="https://github.com/user-attachments/assets/fd439165-a48f-4c32-9721-7f9fdd787b85" />


## Tech Stack

- **FastAPI** — web framework
- **SQLAlchemy** — ORM
- **Alembic** — database migrations
- **PostgreSQL** — production database (SQLite for development/testing)
- **Pydantic** — request/response validation
- **python-jose** — JWT token handling
- **passlib + bcrypt** — password hashing
- **pytest** — automated testing

## Project Structure

```
app/
├── main.py                # Application entry point
├── api/                   # HTTP route handlers
│   ├── auth.py            # Register, login
│   ├── users.py           # User profile
│   ├── courses.py         # Course CRUD
│   ├── enrollments.py     # Enrollment logic
│   └── router.py          # Central router
├── core/
│   ├── config.py          # App settings (env vars)
│   └── security.py        # JWT + password hashing
├── db/
│   ├── base.py            # Model imports for Alembic
│   ├── base_class.py      # SQLAlchemy Base class
│   └── session.py         # Database engine + session
├── dependencies/
│   └── auth.py            # Auth guards (Depends)
├── models/                # SQLAlchemy models
│   ├── user.py
│   ├── course.py
│   └── enrollment.py
├── schemas/               # Pydantic request/response models
│   ├── user.py
│   ├── course.py
│   ├── enrollment.py
│   └── token.py
└── services/              # Business logic
    ├── user_service.py
    ├── course_service.py
    ├── enrollment_service.py
    └── exceptions.py
tests/                     # Automated test suite
alembic/                   # Database migrations
```

## Setup Instructions

### 1. Clone and create virtual environment

```bash
git clone <repository-url>
cd sol
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/course_enrollment
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

For development with SQLite, you can omit `DATABASE_URL` (defaults to `sqlite:///./sql_app.db`).

### 4. Run database migrations

```bash
python -m alembic upgrade head
```

### 5. Start the server

```bash
uvicorn app.main:app --reload
```

API docs available at: `http://localhost:8000/docs`

## How to Run Migrations

```bash
# Apply all migrations
python -m alembic upgrade head

# Create a new migration after model changes
python -m alembic revision --autogenerate -m "description"

# View migration history
python -m alembic history
```

## How to Run Tests

```bash
pytest tests/ -v
```

Tests use a separate SQLite database (`test.db`) and create/drop all tables per test for full isolation.

## API Endpoints

### Authentication
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | Public | Register a new user |
| POST | `/auth/login` | Public | Login, returns JWT |
| GET | `/users/me` | Bearer | Get current user profile |

### Courses
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/courses/` | Public | List active courses |
| GET | `/courses/{id}` | Public | Get course by ID |
| POST | `/courses/` | Admin | Create course |
| PATCH | `/courses/{id}` | Admin | Update/deactivate course |

### Enrollments
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/enrollments/` | Student | Enroll in course |
| DELETE | `/enrollments/{course_id}` | Student | Deregister from course |
| GET | `/enrollments/admin/all` | Admin | View all enrollments |
| GET | `/enrollments/admin/course/{id}` | Admin | View course enrollments |
| DELETE | `/enrollments/admin/{enrollment_id}` | Admin | Remove student |

## Business Rules

- Students can enroll in courses; admins cannot
- A student cannot enroll in the same course twice
- Enrollment fails if the course is full (capacity reached)
- Enrollment fails if the course is inactive
- Inactive users cannot authenticate
- Courses are deactivated (soft delete), never deleted
