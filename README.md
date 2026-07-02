# Smart Task Management System

A production-grade, secure, and responsive Django web application designed to demonstrate senior-level backend engineering principles, RESTful API design, database optimizations, and robust security standards.

---

## Table of Contents
1. [Project Overview & Key Features](#project-overview--key-features)
2. [Technology Stack](#technology-stack)
3. [Folder Structure](#folder-structure)
4. [Installation & Local Setup](#installation--local-setup)
5. [Database Migrations & Architecture](#database-migrations--architecture)
6. [Security Implementations](#security-implementations)
7. [REST API Documentation](#rest-api-documentation)
8. [UI/UX & Page Descriptions](#uiux--page-descriptions)
9. [Interview Q&A Guide (Technical Deep-Dive)](#interview-qa-guide-technical-deep-dive)
10. [Professional Resume Points](#professional-resume-points)

---

## Project Overview & Key Features

The **Smart Task Management System** is built to showcase standard backend development patterns, clean modular code (adhering to PEP 8), and structured REST APIs.

### Key Capabilities:
*   **User Lifecycle Management**: Registration, Login, Logout, and full password reset workflow (utilizing Django's authentication system and custom forms with email simulation).
*   **Dynamic Interactive Dashboard**: Personalized dashboards with analytical metrics (total, pending, completed, overdue counts, completion rates) and live charts (powered by Chart.js).
*   **Complete Task CRUD**: Creating, reading, updating, and deleting tasks with form validation, date verification, and user isolation.
*   **Filtering, Searching, & Ordering**: Search tasks by title/description, filter by status, priority, or categories (tags), and sort dynamically by due date, creation date, or priority.
*   **Tag Management**: Create and delete custom categorization tags with a strict unique-together constraint per user.
*   **Production-Grade REST APIs**: Full RESTful CRUD endpoints for both Tasks and Tags, powered by Django REST Framework (DRF), utilizing Token Authentication and proper HTTP status codes.
*   **Built-in API Documentation Center**: A beautiful, responsive in-app documentation center explaining authentication, headers, parameters, and payloads.
*   **Developer Profile Portal**: View details, customized avatar color choices, and a secure show/hide/copy API Access Token widget for developers to interact with the API immediately.

---

## Technology Stack

*   **Language**: Python 3.10+
*   **Backend Framework**: Django 5.x
*   **REST Framework**: Django REST Framework (DRF) 3.15.x
*   **Database**: SQLite (Local development default; designed for seamless PostgreSQL migration via environment variables)
*   **Form / Filter Libraries**: `django-filter` & custom django widgets
*   **Styling & UI**: Bootstrap 5, Bootstrap Icons, custom Vanilla CSS (supporting modern gradients, glassmorphism, responsive tables, and metrics cards)
*   **JavaScript**: Vanilla ES6 (for auto-dismissing toast alerts, delete confirmations, and token copying)
*   **Unit Testing**: Django TestCase & APITestCase (comprehensive test coverage for models, signals, views, and REST endpoints)

---

## Folder Structure

Below is the clean and modular directory tree of the application:

```text
Smart Task Management System/
│
├── manage.py                   # Django CLI administrative entry point
├── requirements.txt            # Project dependencies and version pinning
├── db.sqlite3                  # Development database
├── README.md                   # Project documentation, setup guide, and QA
│
├── smart_task_manager/         # Project core configuration directory
│   ├── __init__.py
│   ├── asgi.py
│   ├── wsgi.py
│   ├── urls.py                 # Main URL routing configuration
│   └── settings.py             # Project-wide settings (Apps, DRF, Auth, Message tags)
│
└── tasks/                      # Core business logic application (Django App)
    ├── __init__.py
    ├── admin.py                # Admin dashboard registrations
    ├── apps.py
    ├── forms.py                # Server-side validation forms (Registration, Tasks, Tags)
    ├── models.py               # Database schemas (Task, Tag, Profile)
    ├── serializers.py          # DRF Serializers (TaskSerializer, TagSerializer)
    ├── urls.py                 # HTML view routes
    ├── api_urls.py             # DRF REST API routes (routers)
    ├── views.py                # HTML view controllers & business logic
    ├── api_views.py            # DRF Viewsets for Tasks and Tags
    ├── tests.py                # Automated Web and API test suite
    │
    ├── migrations/             # Database migration files
    │   ├── 0001_initial.py
    │   └── __init__.py
    │
    ├── static/                 # Static assets directory
    │   ├── css/
    │   │   └── style.css       # Premium custom stylesheets (Variables, Glassmorphism, Badges)
    │   └── js/
    │       └── main.js         # Client-side operations (Alerts, confirmations, date helpers)
    │
    └── templates/              # HTML templates
        └── tasks/
            ├── base.html       # Primary layout shell (Navbar, Alerts, Footer)
            ├── dashboard.html  # Analytical dashboard with metrics and Chart.js graphs
            ├── profile.html    # Profile customizer and API token copying tool
            ├── tag_list.html   # Tag management dashboard (Creation & removal)
            ├── task_detail.html# Detailed task overview
            ├── task_form.html  # Unified Create / Edit task form with validations
            ├── task_list.html  # Paginated task list with filter controls
            ├── api_docs.html   # REST API Documentation center
            └── auth/           # Authentication templates
                ├── login.html
                ├── register.html
                ├── password_reset_form.html
                ├── password_reset_email.html
                ├── password_reset_subject.txt
                ├── password_reset_done.html
                ├── password_reset_confirm.html
                └── password_reset_complete.html
```

---

## Installation & Local Setup

Follow these steps to set up and run the application locally on your machine:

### 1. Clone & Navigate to Workspace
```bash
git clone <repository-url>
cd "Smart Task Management System"
```

### 2. Set Up a Virtual Environment
Create and activate a python virtual environment:
*   **Windows (PowerShell)**:
    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```
*   **macOS / Linux**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

### 3. Install Dependencies
Install all packages pinned in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Run Migrations
Generate database tables for schemas:
```bash
python manage.py migrate
```

### 5. Create a Superuser
Create an administrative user to access Django's default admin panel (`/admin/`):
```bash
python manage.py createsuperuser
```

### 6. Run the Development Server
Start the local server:
```bash
python manage.py runserver
```
Open your browser and navigate to `http://127.0.0.1:8000/`.

---

## Database Migrations & Architecture

The database model structure is optimized for normalized storage, fast lookup, and cascading integrity rules.

### Models:
1.  **User (django.contrib.auth.models)**: Core user model.
2.  **Profile**: Extends User (One-to-One relationship) to add extra customization (bio, profile avatar colors). Auto-instantiated via Django `post_save` signals on User creation.
3.  **Tag**: Represents custom labels (Foreign Key to User). Includes `Meta` unique-together constraints `('name', 'user')` to prevent duplicate tag names per account.
4.  **Task**: Contains title, description, status (`PENDING`, `IN_PROGRESS`, `COMPLETED`), priority (`LOW`, `MEDIUM`, `HIGH`), due_date, and foreign keys connecting it to User and Tag (Many-to-Many).

```
   +-------------------+          +-------------------+
   |     Profile       |1        1|     User          |
   |-------------------|----------|-------------------|
   | user (One-to-One) |          | id (PK)           |
   | avatar_color      |          | username          |
   | bio               |          | password          |
   +-------------------+          +-------------------+
                                    |1           |1
                                    |            |
                                    |*           |*
                              +-----------+  +-----------+
                              |   Task    |  |    Tag    |
                              |-----------|  |-----------|
                              | id (PK)   |  | id (PK)   |
                              | user (FK) |  | user (FK) |
                              | title     |  | name      |
                              | due_date  |  +-----------+
                              | priority  |       |*
                              | status    |       |
                              | tags (M2M)========+ (Many-to-Many relationship)
                              +-----------+
```

### Database Migration Commands:
If you make changes to any model in `tasks/models.py`:
1.  Create migration file: `python manage.py makemigrations tasks`
2.  Apply migration: `python manage.py migrate`

---

## Security Implementations

*   **Authentication & Session Isolation**: Users can only view, edit, or delete Tasks and Tags that belong to their specific database records. Views return a safe 404 (Not Found) if a user tries to query database IDs belonging to other users.
*   **CSRF Protection**: All form submissions (HTML and API sessions) include Django's built-in CSRF token protection.
*   **Password Hashing**: Django's cryptographic PBKDF2 hashing algorithm secures passwords.
*   **Server-side Validation**: Data validation is enforced inside Django forms (`clean_due_date` to prevent past dates, `clean_name` for tag duplication) and DRF Serializers (`validate_due_date` and `validate_name`).
*   **Input Sanitization & Injection Prevention**: SQL Injection is mitigated through Django's ORM parameterization. HTML injection is blocked by auto-escaping in Django templates.

---

## REST API Documentation

All REST API endpoints are prefix-routed under `/api/`. Requests must include `Content-Type: application/json` and the auth header.

### Endpoints Overview

| Action | HTTP Method | Endpoint Route | Authentication Required | Description |
|:---|:---|:---|:---|:---|
| **Get Auth Token** | `POST` | `/api/token/` | No | Exchange username/password for a token key |
| **List Tasks** | `GET` | `/api/tasks/` | Yes | List, search, filter, and sort tasks |
| **Create Task** | `POST` | `/api/tasks/` | Yes | Create a new task |
| **Retrieve Task** | `GET` | `/api/tasks/<id>/` | Yes | Get task details |
| **Update Task** | `PUT` | `/api/tasks/<id>/` | Yes | Replace all fields of a task |
| **Partial Update**| `PATCH` | `/api/tasks/<id>/` | Yes | Modify selected fields (e.g. status) |
| **Delete Task** | `DELETE` | `/api/tasks/<id>/` | Yes | Delete a task |
| **List Tags** | `GET` | `/api/tags/` | Yes | List and search user tags |
| **Create Tag** | `POST` | `/api/tags/` | Yes | Create a tag |
| **Delete Tag** | `DELETE` | `/api/tags/<id>/` | Yes | Delete a tag |

---

## UI/UX & Page Descriptions

The application features a modern dark/light glassmorphic UI styled with Bootstrap 5 and custom CSS.

*   **Login & Register Pages**: Simple card-based layout with interactive password visibility toggles and error prompts.
*   **Dashboard**: Features 4 key metric cards: Total, Pending, Completed, and Overdue tasks. Integrates a dynamic overall progress bar and interactive Chart.js doughnut & bar charts mapping status and priority distribution.
*   **Task Hub**: Responsive table showing descriptions, tag pill-badges, status labels, priority levels, and due dates (red-flagged if overdue). Supports pagination (10 per page), ordering parameters, status/priority filtering dropdowns, and search bars.
*   **Profile Manager**: Form to update personal details (first name, last name, email) and customized details (bio, color theme). Includes an API Token copyable portal that enables developers to copy their secret keys with a click.
*   **API Docs Center**: In-app documentation reference illustrating endpoints, payloads, HTTP codes, and sample cURL requests.

---

## Interview Q&A Guide (Technical Deep-Dive)

Use these questions and answers to prepare for Python/Django backend developer interviews:

### Q1: How did you implement user-task isolation in Django?
**Answer**: Isolation is enforced at the database query level. In HTML views, instead of doing `Task.objects.all()`, I query `Task.objects.filter(user=request.user)`. For detailed retrieval or updates, using `get_object_or_404(Task, pk=pk, user=request.user)` ensures that if a logged-in user requests a task ID belonging to another user, the server safely responds with a `404 Not Found` rather than a `403 Forbidden`. This mitigates "ID harvesting" attempts. Similarly, in DRF, the `get_queryset()` method inside the viewsets is overridden to return `Task.objects.filter(user=self.request.user)`.

### Q2: What are Django Signals, and how did you use them in this project?
**Answer**: Signals allow decoupled applications to get notified when actions occur elsewhere in the framework. I used `post_save` signals on Django's core `User` model to automatically instantiate a matching `Profile` model whenever a new user registers. This ensures every account has a profile color configuration and bio field, keeping user creation logic and profile setup cohesive without bloating the signup controller views.

### Q3: How do you optimize database queries in Django to avoid N+1 queries?
**Answer**: In Django, querying a model with foreign keys or many-to-many relationships can trigger separate database hits for each related object (the N+1 query problem). To optimize this, Django offers:
*   `select_related` (uses SQL `JOIN` for single-value foreign keys).
*   `prefetch_related` (performs a separate lookup query and joins python-side for many-to-many and reverse relations).
In this application, if task lists were larger, we would update our queries to `Task.objects.filter(user=request.user).prefetch_related('tags')` to load tag entities in a single batch, reducing query counts on lists.

### Q4: Why did you use Django REST Framework serializers and what validations did you put in?
**Answer**: DRF Serializers convert complex model instances to JSON output and validate incoming JSON payloads back to Python types. I implemented custom business-rule validations inside both standard Django forms and DRF serializers:
*   `validate_due_date` (Serializer) and `clean_due_date` (Form) inspect incoming dates to ensure they aren't in the past.
*   `validate_name` ensures tag names are trimmed and checks that the user does not create a duplicate tag, matching our database-level unique constraint.

### Q5: How does DRF Token Authentication work? What are its pros and cons compared to JWT?
**Answer**: DRF Token Authentication maps a random string key to a User model in the database (`authtoken_token` table). When a client sends a request with `Authorization: Token <key>`, Django looks up the token in the database to authenticate the user.
*   **Pros**: Simple implementation; easy to revoke (simply delete the token row from the database).
*   **Cons**: Requires a database lookup on every request (which can slow down scaling; solved by caching tokens in Redis).
*   **JWT alternative**: JSON Web Tokens encode user payload and signature directly. They don't require database lookups (stateless verification), but revoking them prior to expiration is difficult without maintaining a blacklist.

---

## Professional Resume Points

Add these accomplishments to your software engineering resume:

*   **Engineered a Secure Smart Task Management Web Application** utilizing Python, Django 5, SQLite, and DRF, implementing clean MVC architecture, RESTful API routing, and PEP 8 guidelines.
*   **Implemented Token-Based Authentication & User Isolation Security Protocols** across backend views and REST endpoints, mitigating unauthorized data access vectors by restricting database lookups to the authenticated user context.
*   **Developed Complex Query Filtering, Ordering, and Search Pipelines** inside Django ORM utilizing annotate/Case/When constructs, and integrated DRF Viewsets to deliver efficient paginated JSON payloads.
*   **Created a Decoupled Database Signaling Schema** mapping Django's `post_save` signals to handle automated user profile creations, enforcing referential integrity and clean model separations.
*   **Designed a Modern Front-End Dashboard Interface** using Bootstrap 5, custom CSS (glassmorphism tokens), and integrated Chart.js visualization libraries mapping user task metrics and priority indicators dynamically.
