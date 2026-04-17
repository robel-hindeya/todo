# Backend (Django + DRF)

This folder contains the Django backend used by the Expo app for account + sync.

## Quick start (local)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Or:

```bash
cd backend
make venv install migrate run
```

## Django admin

- Admin URL: `http://localhost:8000/` (redirects to `/admin/`)
- Create an admin user:
  - Interactive: `python manage.py createsuperuser`
  - Non-interactive: `python manage.py create_user --username admin --password admin --superuser`

## API

- `POST /api/auth/signup` -> `{ "tokens": { "access": "...", "refresh": "..." } }`
- `POST /api/auth/token` -> `{ "access": "...", "refresh": "..." }`
- `POST /api/auth/token/refresh` -> `{ "access": "..." }`
- `POST /api/sync` (Bearer token) -> `{ "tasks": [...], "notes": [...] }`
- `GET /api/todos/` (Bearer token) -> `[ { "id": 1, "title": "...", ... } ]`
- `POST /api/todos/` (Bearer token) -> `{ "title": "..." }`

## Smoke test

```bash
curl -sS -X POST http://localhost:8000/api/auth/signup \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo","password":"demo"}' | jq .
```
