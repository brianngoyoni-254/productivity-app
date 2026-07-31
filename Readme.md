# Notes API — Full-Auth Flask Backend

A RESTful Flask backend for a simple notes-taking productivity tool. Users can
sign up, log in, and manage their own private notes. Authentication is
handled with JWTs (access + refresh tokens), and every notes route is
protected so users can only ever see or modify their own data.

## Description

This project is a Flask API built with the application-factory pattern. It
uses:

- **Flask** for the web framework
- **Flask-SQLAlchemy** for the ORM / models
- **Flask-Migrate** for database migrations
- **Flask-Bcrypt** for password hashing
- **Flask-JWT-Extended** for signup/login authentication (access + refresh
  tokens)
- **Flask-CORS** for cross-origin requests
- **Marshmallow** for request/response schema validation
- **Faker** for generating seed data
- **pytest** for the test suite

There are two resources: `User` (auth) and `Note` (the productivity
resource), related one-to-many — a user has many notes, and every note
belongs to exactly one user.

## Installation

1. Clone the repo and move into it:
   ```bash
   git clone <your-repo-url>
   cd notesapp
   ```
2. Install dependencies with pipenv:
   ```bash
   pipenv install
   pipenv shell
   ```
3. Set up the database (creates `instance/app.db` and applies migrations):
   ```bash
   flask db init      # only the first time
   flask db migrate -m "initial migration"
   flask db upgrade
   ```
4. Seed the database with sample users and notes:
   ```bash
   python seed.py
   ```

## Running the app

```bash
python run.py
```

The API will be available at `http://localhost:5000`.

To run the test suite:

```bash
pytest
```

## Environment variables (optional)

- `SECRET_KEY` — Flask secret key
- `JWT_SECRET_KEY` — secret used to sign JWTs
- `DATABASE_URL` — overrides the default sqlite database location

## API Endpoints

### Auth (`/api/auth`)

| Method | Endpoint         | Auth required | Description |
|--------|------------------|:---:|--------------|
| POST   | `/api/auth/signup`  | No  | Create a new user. Body: `username`, `email`, `password`. Returns the created user plus an access & refresh token. |
| POST   | `/api/auth/login`   | No  | Log in with `username` + `password`. Returns an access & refresh token. |
| POST   | `/api/auth/refresh` | Yes (refresh token) | Exchange a valid refresh token for a new access token. |
| GET    | `/api/auth/me`      | Yes | Return the currently authenticated user's profile. |
| POST   | `/api/auth/logout`  | Yes | Confirms logout (client discards the token; JWTs here are stateless). |

### Notes (`/api/notes`)

| Method | Endpoint            | Auth required | Description |
|--------|---------------------|:---:|--------------|
| POST   | `/api/notes/`          | Yes | Create a note. Body: `title`, `content`, optional `category` (defaults to `General`). |
| GET    | `/api/notes/`          | Yes | List the current user's notes. Supports `?page=` and `?per_page=` query params, returns a `pagination` object alongside `notes`. |
| GET    | `/api/notes/<id>`      | Yes | Get a single note by id (only if it belongs to the current user, else `404`). |
| PATCH  | `/api/notes/<id>`      | Yes | Partially update a note's `title`, `content`, `category`, and/or `is_archived`. |
| DELETE | `/api/notes/<id>`      | Yes | Delete a note. |

All notes routes require a valid JWT access token in the
`Authorization: Bearer <token>` header, and every lookup is scoped to
`user_id`, so one user can never read, edit, or delete another user's notes
(a mismatched or missing note returns `404`, not `403`, to avoid leaking
whether the resource exists).

## Project structure

```
notesapp/
├── app/
│   ├── __init__.py       # application factory
│   ├── models.py         # User, Note models
│   ├── schemas.py        # marshmallow schemas
│   └── routes/
│       ├── auth.py       # signup/login/refresh/me/logout
│       └── notes.py      # notes CRUD + pagination
├── config.py              # Dev/Test/Prod config
├── run.py                 # entry point
├── seed.py                 # sample data generator
├── conftest.py             # pytest fixtures
├── test_auth.py
├── test_models.py
├── test_notes.py
├── Pipfile
└── README.md
```

## Tests

The test suite (`pytest`) covers:

- Signup/login/refresh/me/logout, including duplicate username/email and bad
  credentials
- Model behavior: password hashing, `to_dict()` serialization, default
  values, relationships
- Notes CRUD, validation errors, pagination, and cross-user access
  protection

Run with:

```bash
pytest -v
```