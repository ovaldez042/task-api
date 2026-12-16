# Task API

A RESTful API for task management built with Python, Django and Django REST Framework. It provides user registration, JWT authentication and secure task management with per-user data isolation.

The project supports SQLite for local development and PostgreSQL for Docker-based environments.

## Features

- User registration with password validation.
- JWT authentication with access and refresh tokens.
- Refresh token rotation and blacklisting.
- Protected task endpoints.
- User-owned tasks with strict data isolation.
- Full CRUD operations.
- Filtering tasks by status.
- Configurable pagination.
- Input validation and appropriate HTTP responses.
- Automated tests using SQLite and PostgreSQL.
- Docker and Docker Compose support.
- Continuous integration with GitHub Actions.

## Technologies

| Technology | Version |
|---|---|
| Python | 3.12 |
| Django | 5.2.19 |
| Django REST Framework | 3.18.3 |
| Simple JWT | 5.5.1 |
| Psycopg | 3.3.10 |
| PostgreSQL | 17 |
| SQLite | Development database |
| Gunicorn | 23.0.0 |
| Docker | Docker Compose |
| GitHub Actions | CI |

## Requirements

For local development:

- Python 3.12
- pip
- Git

For containerized execution:

- Docker Desktop or Docker Engine
- Docker Compose

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ovaldez042/task-api.git
cd task-api
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file based on `.env.example`.

Configure your Django secret key and development settings:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DB_ENGINE=sqlite
```

Generate a secure secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Never commit your `.env` file or expose production credentials.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

The application will be available at:

`http://127.0.0.1:8000/`

## Docker deployment

Docker Compose runs the Django application with PostgreSQL.

### 1. Configure environment variables

Make sure your `.env` file contains the following database variables:

```env
DB_NAME=task_api
DB_USER=task_api
DB_PASSWORD=your-strong-database-password
```

Keep your actual credentials private.

### 2. Build and start the services

```bash
docker compose up --build -d
```

### 3. Check service status

```bash
docker compose ps
```

PostgreSQL must report `healthy`, and the web service must be running.

### 4. View application logs

```bash
docker compose logs --tail=100 web
```

### 5. Run tests inside Docker

```bash
docker compose exec web python manage.py test
```

### 6. Stop the services

```bash
docker compose down
```

To remove containers and the PostgreSQL data volume:

```bash
docker compose down -v
```

**Warning:** The `-v` option permanently deletes the PostgreSQL data stored in the Compose volume.

The API is exposed on:

`http://127.0.0.1:8000/`

## API documentation

Interactive API documentation is available through Swagger UI:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

Use the **Authorize** control in Swagger UI and provide a valid JWT access token using the Bearer authentication scheme. Public registration and token endpoints do not require authentication.

## Django Admin

The Django Admin interface is available at `http://127.0.0.1:8000/admin/`.

Create an administrator account with:

```bash
python manage.py createsuperuser
```

The task administration list supports filtering by status and due date, searching by task and owner, and viewing task ownership.

## Authentication

The API uses JSON Web Tokens (JWT).

### Register a user

**POST** `/api/auth/register/`

Request:

```json
{
  "username": "john",
  "email": "john@example.com",
  "password": "StrongPassword!2026",
  "password_confirm": "StrongPassword!2026"
}
```

### Obtain tokens

**POST** `/api/auth/token/`

Request:

```json
{
  "username": "john",
  "password": "StrongPassword!2026"
}
```

The response contains an access token and a refresh token.

### Refresh access token

**POST** `/api/auth/token/refresh/`

Request:

```json
{
  "refresh": "your-refresh-token"
}
```

Refresh tokens are rotated and previously used tokens are blacklisted.

### Authenticated requests

Protected endpoints require the access token in the Authorization header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### JWT configuration

- Access token lifetime: 15 minutes.
- Refresh token lifetime: 1 day.
- Refresh token rotation: enabled.
- Blacklisting after rotation: enabled.

## Task endpoints

All task endpoints require authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tasks/` | List own tasks |
| POST | `/api/tasks/` | Create a task |
| GET | `/api/tasks/{id}/` | Retrieve own task |
| PUT | `/api/tasks/{id}/` | Replace a task |
| PATCH | `/api/tasks/{id}/` | Partially update a task |
| DELETE | `/api/tasks/{id}/` | Delete a task |

### Create a task

**POST** `/api/tasks/`

Request:

```json
{
  "title": "Complete project documentation",
  "description": "Update the project README",
  "status": "pending",
  "due_date": "2026-12-25"
}
```

The task owner is assigned automatically from the authenticated user. The `owner` field is read-only.

### Task fields

| Field | Type | Description |
|---|---|---|
| id | Integer | Automatically generated identifier |
| title | String | Task title, maximum 200 characters |
| description | String | Optional description |
| status | String | Task status |
| owner | Integer | Associated user identifier, read-only |
| due_date | Date | Due date in YYYY-MM-DD format |

### Available statuses

| Value | Description |
|---|---|
| `pending` | Pending |
| `in_progress` | In progress |
| `done` | Done |

## Filtering and pagination

### Filter by status

```http
GET /api/tasks/?status=pending
```

Valid values:

- `pending`
- `in_progress`
- `done`

Invalid status values return HTTP 400.

### Pagination

- Default page size: 10 tasks.
- Maximum page size: 50 tasks.
- Page size can be customized using `page_size`.

Example:

```http
GET /api/tasks/?page=1&page_size=5
```

The response includes the total count, next and previous page links, and the results.

## User data isolation

Each task belongs to an authenticated user.

The API enforces ownership at the queryset level:

- Users can list only their own tasks.
- Users cannot retrieve another user's tasks.
- Users cannot update or delete another user's tasks.
- Task ownership is assigned by the server.
- The owner field cannot be modified through the API.

## HTTP status codes

| Code | Meaning |
|---|---|
| 200 OK | Successful retrieval or update |
| 201 Created | Resource created |
| 204 No Content | Resource deleted |
| 400 Bad Request | Invalid data or filter |
| 401 Unauthorized | Authentication required or invalid token |
| 404 Not Found | Resource not found or not owned by the user |

## Automated tests

Run the test suite locally:

```bash
python manage.py test
```

Run it using Docker and PostgreSQL:

```bash
docker compose exec web python manage.py test
```

The current test suite contains 23 tests covering:

- User registration.
- Password validation and confirmation.
- JWT token generation.
- JWT refresh and token rotation.
- Refresh token blacklisting.
- Authentication requirements.
- Access using real JWTs.
- User task isolation.
- Task CRUD operations.
- Input validation.
- Pagination and status filtering.

## Continuous integration

GitHub Actions runs automated checks on pushes and pull requests targeting the `main` branch.

The CI workflow:

1. Sets up Python 3.12.
2. Starts a PostgreSQL 17 service.
3. Installs project dependencies.
4. Runs Django system checks.
5. Checks for missing migrations.
6. Executes the automated test suite against PostgreSQL.

Workflow configuration:

`.github/workflows/ci.yml`

## Project structure

```text
task-api/
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|-- config/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- tasks/
|   |-- migrations/
|   |-- models.py
|   |-- serializers.py
|   |-- views.py
|   |-- urls.py
|   |-- tests.py
|   |-- test_admin.py
|   `-- admin.py
|-- wheelhouse/
|   `-- .gitkeep
|-- .dockerignore
|-- .env.example
|-- .gitignore
|-- Dockerfile
|-- docker-compose.yml
|-- LICENSE
|-- manage.py
|-- requirements.txt
`-- README.md
```

## Technical decisions

- **Django REST Framework:** API views, serialization, validation and HTTP responses.
- **Simple JWT:** Stateless authentication using access and refresh tokens.
- **Django user model:** User management and password hashing.
- **ModelViewSet:** Centralized CRUD operations.
- **Queryset ownership filtering:** Enforces per-user task isolation.
- **SQLite:** Simplifies local development.
- **PostgreSQL:** Provides a production-oriented relational database.
- **Docker Compose:** Coordinates the API and database services.
- **Gunicorn:** Runs the Django application in the container.
- **GitHub Actions:** Automates checks and tests.
- **Automated tests:** Validate authentication, authorization and API behavior.

## AI-assisted development

ChatGPT was used as a development support tool for requirement analysis, implementation guidance, code review and troubleshooting. Proposed changes were reviewed and tested.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
