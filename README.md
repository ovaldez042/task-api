# Task API

REST API for task management, developed with Python, Django and Django REST Framework.

The API provides user registration, JWT authentication and task management through CRUD operations. Each authenticated user can access and manage only their own tasks.

## Features

- User registration with password validation.
- JWT authentication using access and refresh tokens.
- Refresh token rotation and blacklisting.
- Protected task endpoints.
- User-owned tasks and access isolation.
- Create, retrieve, update and delete tasks.
- Filter tasks by status.
- Configurable pagination.
- Input validation and appropriate HTTP responses.
- Automated tests.

## Technologies

| Technology | Version |
|---|---|
| Python | 3.12 |
| Django | 5.2.19 |
| Django REST Framework | 3.18.3 |
| Simple JWT | 5.5.1 |
| SQLite | Development database |
| Git | Version control |

## Requirements

- Python 3.12.
- pip.
- Git.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ovaldez042/task-api.git
cd task-api
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Use the generated value for `DJANGO_SECRET_KEY`. Do not publish the `.env` file.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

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

The response includes an access token and a refresh token.

### Refresh access token

**POST** `/api/auth/token/refresh/`

Request:

```json
{
  "refresh": "your-refresh-token"
}
```

Refresh tokens are rotated and previously used refresh tokens are blacklisted.

### Authenticated requests

Protected endpoints require the access token in the Authorization header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Token configuration:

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

Valid values are `pending`, `in_progress` and `done`.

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
- Task ownership is assigned by the server and cannot be changed through the API.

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

Run the test suite with:

```bash
python manage.py test
```

The current test suite contains 19 tests covering:

- User registration.
- Password validation and confirmation.
- JWT token generation.
- JWT refresh and token rotation.
- Refresh token blacklisting.
- Access using a real JWT.
- Authentication requirements.
- User task isolation.
- Task CRUD operations.
- Input validation.
- Pagination and status filtering.

## Project structure

```text
task-api/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── admin.py
├── .env.example
├── .gitignore
├── LICENSE
├── manage.py
├── requirements.txt
└── README.md
```

## Technical decisions

- **Django REST Framework:** Provides API views, serialization, validation and HTTP response handling.
- **Simple JWT:** Implements stateless authentication using access and refresh tokens.
- **Django user model:** Provides user management and password hashing.
- **ModelViewSet:** Centralizes CRUD operations.
- **Queryset ownership filtering:** Ensures users can access only their own tasks.
- **SQLite:** Simplifies local development without requiring an external database.
- **PageNumberPagination:** Controls response size and pagination.
- **Automated tests:** Validate authentication, authorization and API behavior.

## Future improvements

- PostgreSQL integration.
- OpenAPI documentation with Swagger UI.
- Docker and Docker Compose.
- Continuous integration with GitHub Actions.
- Additional integration and security tests.

## AI-assisted development

ChatGPT was used as a development support tool for requirement analysis, implementation guidance, code review and troubleshooting. Proposed changes were reviewed and tested locally.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
