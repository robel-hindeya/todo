# Xedom Backend (Django + Neon)

This backend stores user accounts and syncs tasks/notes across devices.

## 1) Setup (local)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
# Optional: create a demo login user used by the mobile app:
python manage.py create_user --username xedom-todo-backend --password 12345678
python manage.py runserver 0.0.0.0:8000
```

## Deploy on Render (fix `auth_user` missing)

If you see this on Render:

`ProgrammingError: relation "auth_user" does not exist`

it means migrations were not run on the production database.

- In Render, set your **Start Command** to run migrations before Gunicorn:

  ```bash
  cd backend && bash scripts/render_start.sh
  ```

- Then redeploy. (This will run `python manage.py migrate --noinput` and `python manage.py collectstatic --noinput` automatically.)
- To log into Django admin, create an admin user once (Render Shell):

  ```bash
  cd backend && python manage.py createsuperuser
  ```

## 2) Environment

Create `backend/.env`:

- `SECRET_KEY` – Django secret
- `DEBUG` – `1` or `0`
- `DATABASE_URL` – Postgres connection string (optional; defaults to SQLite if not set)

```text
# Local Postgres (no SSL):
postgresql://USER:PASSWORD@localhost:5432/DBNAME

# Hosted Postgres (Neon/Render/etc.):
postgresql://USER:PASSWORD@HOST:5432/DBNAME?sslmode=require
```

## 3) API

- `POST /api/auth/signup` `{ "username": "name", "password": "pass" }`
- `POST /api/auth/token` `{ "username": "name", "password": "pass" }` -> JWT tokens
- `GET /api/me` -> profile
- `PATCH /api/me` `{ "display_name": "...", "gender": "male|female|other|null", "bio": "..." }`
- `POST /api/me/avatar` multipart form: `avatar` file
- `POST /api/sync` `{ "tasks": [...], "notes": [...] }` (JWT required)
