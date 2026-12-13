# Backend
Django + Django REST Framework API. Handles accounts, farms, fields, scans and administration.

## First-time setup (Windows, VS Code terminal)

Run these from the `backend` folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py createsuperuser
```

`createsuperuser` asks for an email, full name and password. This account opens the admin site.

## Run the backend

```
.venv\Scripts\python manage.py runserver
```

- Health check: http://127.0.0.1:8000/api/health/
- Admin site: http://127.0.0.1:8000/admin/

## Run the tests

```
.venv\Scripts\python manage.py test
```

## Folder layout

- `config/` – project settings and the main URL list
- `core/` – shared things (health check)
- `accounts/` – the user model; registration, login and profile (Sprint 1)
