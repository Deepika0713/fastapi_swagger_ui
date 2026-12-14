# Secured FastAPI Service

A FastAPI REST API designed with OpenAPI/Swagger and secured with OAuth2 password login, Argon2 password hashing, JWT Bearer authentication, and role-based access control (RBAC).

## Features

- **OpenAPI / Swagger UI:** Interactive API documentation at `/docs` with built-in Bearer authentication.
- **JWT Authentication:** Issues signed `HS256` access tokens via `POST /token` with a 30-minute expiration.
- **Password Hashing:** Uses `pwdlib` with Argon2 for secure password verification.
- **Role-Based Authorization (RBAC):** Separates standard authenticated endpoints (`get_current_user`) from admin-only endpoints (`require_role("admin")`).
- **CRUD Endpoints:** Supports listing, creating (`POST`), and deleting (`DELETE`) items with Pydantic validation.

## Project Structure

```text
swagger/
├── openapi.yaml        # OpenAPI 3.0 specification exported from Swagger Editor
└── app/
    ├── __init__.py
    ├── auth.py         # Password hashing, JWT creation/decoding, and RBAC dependencies
    └── main.py         # FastAPI app, login route, and protected endpoints
```

## Prerequisites

- Python 3.9+
- Virtual environment (`venv`)

## Installation

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn pyjwt "pwdlib[argon2]" python-multipart
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn pyjwt "pwdlib[argon2]" python-multipart
```

## Configuration

Set a strong secret key in your environment before running in production (defaults to a development key if unset):

```powershell
# Windows PowerShell
$env:JWT_SECRET = "your-long-random-secret-key"
```

```bash
# macOS / Linux
export JWT_SECRET="your-long-random-secret-key"
```

## Running the Server

```bash
uvicorn app.main:app --reload
```

Once running, the API is available at `http://127.0.0.1:8000` and interactive docs are at `http://127.0.0.1:8000/docs`.

## Demo Users

| Username | Password | Role | Permissions |
| :--- | :--- | :--- | :--- |
| `alice` | `secret123` | `admin` | Full access (including `GET /admin/stats` and `DELETE /items/{item_id}`) |
| `bob` | `secret123` | `viewer` | Authenticated access (`GET /me`, `GET /items`, `POST /items`; `403` on admin routes) |

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/token` | Public | Authenticates `username` and `password` (`x-www-form-urlencoded`) and returns a Bearer JWT |
| `GET` | `/me` | Authenticated | Returns the current user's username and role |
| `GET` | `/items` | Authenticated | Lists all items |
| `POST` | `/items` | Authenticated | Creates a new item (`name`, optional `description`) and returns `201 Created` |
| `DELETE` | `/items/{item_id}` | `admin` only | Deletes an item by ID (`403` for non-admins, `404` if not found) |
| `GET` | `/admin/stats` | `admin` only | Returns admin statistics (`403` for non-admins) |

## Testing the API

### 1. Swagger UI

1. Open `http://127.0.0.1:8000/docs`.
2. Click **Authorize** at the top right.
3. Enter `username` (`alice` or `bob`) and `password` (`secret123`), leaving `client_id` and `client_secret` blank.
4. Click **Authorize**, then **Close**.
5. Expand any endpoint, click **Try it out**, and click **Execute**.

### 2. Postman

1. **Get a token:** Send a `POST` request to `http://127.0.0.1:8000/token`.
   - Under **Body**, select **`x-www-form-urlencoded`**.
   - Add two rows: `username` = `alice`, `password` = `secret123`.
   - Click **Send** and copy `access_token` from the response.
2. **Call protected routes:** Open a request for `GET /items`, `POST /items`, or `DELETE /items/2`.
   - Under **Authorization**, select **Bearer Token** and paste the `access_token`.
   - For `POST /items`, set **Body > raw > JSON** to `{"name": "Laptop", "description": "Work device"}`.
   - Click **Send**.

### 3. PowerShell

```powershell
# Log in and store the token
$token = (Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/token" -Body @{ username = "alice"; password = "secret123" }).access_token
$headers = @{ Authorization = "Bearer $token" }

# List items
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/items" -Headers $headers

# Create an item
$body = '{"name": "Laptop", "description": "Work device"}'
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/items" -Headers $headers -ContentType "application/json" -Body $body

# Delete item 2 (admin only)
Invoke-RestMethod -Method Delete -Uri "http://127.0.0.1:8000/items/2" -Headers $headers
```

## Production Notes

- Replace the in-memory `USERS_DB` and `ITEMS_DB` dictionaries with a persistent database such as SQLite or PostgreSQL via SQLAlchemy.
- Always set `JWT_SECRET` via environment variables or a `.env` file rather than using the development fallback.
