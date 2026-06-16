# TeamBoard B2B Knowledge Base API Backend

TeamBoard is an AI-powered Knowledge Base API service sold as a B2B product. It allows corporate clients to register, obtain credentials (API key and JWT tokens), search a curated database of common technical Q&A entries, and access a usage tracking dashboard (for platform admins).

## Tech Stack
- **Backend Framework**: Django 4.2.13 & Django REST Framework (DRF) 3.15.1
- **Database**: PostgreSQL 15 (Docker) with transparent SQLite local fallback
- **Authentication**: JWT via `djangorestframework-simplejwt`

---

## Getting Started

### 1. Prerequisites
- **Python**: version 3.10+ (tested with Python 3.14 on Windows)
- **Docker**: For running PostgreSQL (optional, automatically falls back to local SQLite if Docker/Postgres is unavailable)

### 2. Installation
Navigate to the project directory and install the pinned dependencies:
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root of the project directory (pre-configured in the repository). It contains:
```env
DB_NAME=teamboard
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=django-insecure-32_chars_random_string_for_teamboard
DEBUG=True
```

### 4. Database Setup & Migrations
To start the PostgreSQL database via Docker:
```bash
docker compose up -d
```
Once the database container is running (or if you are using the local SQLite fallback), apply the migrations to create the database schema:
```bash
python manage.py migrate
```

### 5. Seeding Knowledge Base Entries
Seed the knowledge base with initial Q&A items using our custom Django management command:
```bash
python manage.py seed_kb
```
This inserts 11 technical Q&A records into the database.

### 6. Running the Server
Start the Django development server:
```bash
python manage.py runserver
```
The API will be available at `http://127.0.0.1:8000/`.

---

## API Endpoints

### 1. Register Client (Public)
- **Endpoint**: `POST /api/auth/register/`
- **Request Body**:
  ```json
  {
    "username": "acmecorp",
    "password": "securepass123",
    "company_name": "Acme Corp",
    "email": "dev@acmecorp.com"
  }
  ```
- **Success Response (201)**:
  ```json
  {
    "username": "acmecorp",
    "company_name": "Acme Corp",
    "api_key": "gT8x...auto-generated...",
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
  ```

### 2. Login Client (Public)
- **Endpoint**: `POST /api/auth/login/`
- **Request Body**:
  ```json
  {
    "username": "acmecorp",
    "password": "securepass123"
  }
  ```
- **Success Response (200)**:
  ```json
  {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "company_name": "Acme Corp",
    "api_key": "gT8x..."
  }
  ```

### 3. Query Knowledge Base (Protected)
- **Endpoint**: `POST /api/kb/query/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Request Body**:
  ```json
  {
    "search": "select_related"
  }
  ```
- **Success Response (200)**:
  ```json
  {
    "search": "select_related",
    "count": 1,
    "results": [
      {
        "id": "1",
        "question": "What is select_related in Django ORM?",
        "answer": "select_related performs a SQL JOIN and fetches related objects in a single query to reduce database queries.",
        "category": "database"
      }
    ]
  }
  ```

### 4. Admin Usage Summary (Admin-Only)
- **Endpoint**: `GET /api/admin/usage-summary/`
- **Headers**: `Authorization: Bearer <admin_access_token>`
- **Success Response (200)**:
  ```json
  {
    "total_queries": 2,
    "active_companies": 1,
    "top_search_terms": [
      { "search_term": "select_related", "count": 1 },
      { "search_term": "nonexistentkeyword", "count": 1 }
    ]
  }
  ```

---

## Verification
You can verify the entire setup automatically by running the local verification script:
```bash
python test_api.py
```
This runs the Django server locally and validates all 11 scenarios, ensuring token authentication, transaction-bound querying, logging, and role-based permissions behave exactly as specified.

The Postman collection is also included in the root folder as `teamboard.postman_collection.json`.
