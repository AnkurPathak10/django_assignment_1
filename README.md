# Healthcare Backend API

A Django REST API for user registration, patient records, doctor records, and patient-doctor assignments. The project uses PostgreSQL for data storage and JWT authentication to protect its healthcare endpoints.

## Technologies

- Python and Django
- Django REST Framework (DRF)
- PostgreSQL and Django ORM
- Simple JWT for authentication
- python-dotenv for local configuration

## Requirements

- Python 3.13 (the version used during development)
- PostgreSQL installed and running locally
- An API client such as Postman, Insomnia, or curl

## Local setup

The commands below are for PowerShell on Windows and should be run from the project directory.

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, you can use the virtual environment's Python directly. Replace `python` with `.\.venv\Scripts\python.exe` in the following commands.

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Create a PostgreSQL database

Start PostgreSQL and create a database named `healthcare_db`. In pgAdmin, connect to your server, right-click **Databases**, select **Create → Database**, enter `healthcare_db`, and save.

Alternatively, run this SQL using a PostgreSQL account with permission to create databases:

```sql
CREATE DATABASE healthcare_db;
```

### 4. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and set the PostgreSQL username, password, host, port, and database name to match your installation. The provided defaults use a local PostgreSQL server on port 5432. Also replace `DJANGO_SECRET_KEY` with a new random value. You can generate one with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `DJANGO_SECRET_KEY` in `.env`. For local development, `DJANGO_DEBUG=True` enables Django's debug mode. The `.env` file contains credentials and should not be included when sharing the project; share `.env.example` instead.

### 5. Apply migrations

```powershell
python manage.py migrate
```

Migrations create the database tables used by Django and the application. The configured PostgreSQL server must be running and the database must already exist.

### 6. Start the server

```powershell
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`. Stop the server with `Ctrl+C`.

## Authentication

Register and log in using the endpoints below. Login returns an access token and a refresh token. For every patient, doctor, or mapping request, include the access token in the header:

```text
Authorization: Bearer <access_token>
```

In Postman, choose **Authorization → Bearer Token** and paste the access token. Simple JWT's default access token lifetime is five minutes. This project does not expose a refresh endpoint, so log in again when the access token expires.

### Register

`POST /api/auth/register/`

```json
{
  "name": "Alex Smith",
  "email": "alex@example.com",
  "password": "SensiblePass!891"
}
```

A successful registration returns HTTP `201` with the user's ID, name, and email. Passwords are validated and stored as hashes. Email addresses are used to log in and must be unique.

### Login

`POST /api/auth/login/`

```json
{
  "email": "alex@example.com",
  "password": "SensiblePass!891"
}
```

A successful login returns HTTP `200` and a JSON object containing `access` and `refresh` tokens.

## Patient APIs

All patient endpoints require authentication. A patient belongs to the user who creates the record; users can list and manage only their own patients.

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/patients/` | Create a patient. |
| GET | `/api/patients/` | List the current user's patients. |
| GET | `/api/patients/<id>/` | Get a patient by ID. |
| PUT | `/api/patients/<id>/` | Update a patient. |
| DELETE | `/api/patients/<id>/` | Delete a patient. |

Example request body for POST or PUT:

```json
{
  "name": "Taylor Smith",
  "date_of_birth": "1990-05-20",
  "phone_number": "1234567890",
  "address": "Example address"
}
```

Only `name` is required. The other fields are optional, and a date of birth cannot be in the future. The server sets the patient owner automatically. Deleting a patient also removes their doctor mappings.

## Doctor APIs

All doctor endpoints require authentication. The doctor list is shared: any authenticated user can view, update, or delete a doctor.

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/doctors/` | Create a doctor. |
| GET | `/api/doctors/` | List all doctors. |
| GET | `/api/doctors/<id>/` | Get a doctor by ID. |
| PUT | `/api/doctors/<id>/` | Update a doctor. |
| DELETE | `/api/doctors/<id>/` | Delete a doctor. |

Example request body for POST or PUT:

```json
{
  "name": "Dr. Morgan Lee",
  "specialization": "Cardiology",
  "email": "morgan@example.com",
  "phone_number": "1234567890"
}
```

Only `name` is required. The other fields are optional. Deleting a doctor also removes their patient mappings.

## Patient-doctor mapping APIs

All mapping endpoints require authentication. Users can create and view mappings only for their own patients. The same doctor cannot be assigned to the same patient more than once.

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/mappings/` | Assign a doctor to a patient. |
| GET | `/api/mappings/` | List mappings for the current user's patients. |
| GET | `/api/mappings/<patient_id>/` | List the mappings and doctor details for a patient. |
| DELETE | `/api/mappings/<id>/` | Delete a mapping by its mapping ID. |

Example request body for POST:

```json
{
  "patient": 1,
  "doctor": 1
}
```

Use IDs returned when creating the patient and doctor. The response includes the mapping's own `id`, the patient and doctor IDs, and `doctor_details`. Note that GET uses the **patient ID** in its URL, whereas DELETE uses the **mapping ID**.

## Trying the API

1. Register and log in. Copy the `access` token from the login response.
2. Send a POST request to `/api/patients/` with the token and a patient body. Save the returned patient `id`.
3. Send a POST request to `/api/doctors/` with the token and a doctor body. Save the returned doctor `id`.
4. Send a POST request to `/api/mappings/` with those IDs. Save the returned mapping `id`.
5. Try the list, detail, update, and delete endpoints using the appropriate IDs. Send JSON bodies with `Content-Type: application/json`.

Typical responses include `200 OK` for successful retrieval or update, `201 Created` for creation, `204 No Content` for deletion, `400 Bad Request` for invalid data, `401 Unauthorized` for missing or invalid authentication, and `404 Not Found` for an unavailable record.

## Project structure

- `config/` contains Django settings and the main URL configuration.
- `accounts/` handles registration and login.
- `patients/` handles patient records.
- `doctors/` handles doctor records.
- `mappings/` handles patient-doctor assignments.
- Each app's `migrations/` directory contains its database schema changes.

## Database and sharing

With `POSTGRES_HOST=localhost`, the application connects to PostgreSQL on the computer running Django. Each person running the project locally can configure their own PostgreSQL database in their own `.env` file; their records will be stored separately.

When sharing the source, include `requirements.txt`, `.env.example`, and the migration files. Do not include `.env`, `.venv`, `.tmp`, or `__pycache__` directories. `.gitignore` excludes these from Git, but they must also be excluded manually when creating a ZIP.
