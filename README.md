# Todolist API
A basic API that allows users to create to-do tasks.
This project uses Django REST Framework with JWT authentication for users.

## Local development

Install Python 3.10 and Poetry 1.8. Then clone and enter the project:

```bash
git clone https://github.com/Shizuku-Asami/todolist
cd todolist
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install setuptools==70.3.0
poetry install --no-root
```

The setuptools pin supports the legacy SimpleJWT dependency until it is updated.

Create a local, uncommitted `.env` file:

```dotenv
SECRET_KEY=local-development-only-replace-me
DATABASE_URL=sqlite:///todolist.sqlite3
STATIC_URL=/static/
```

For PostgreSQL, create the database and replace DATABASE_URL with
`postgres://user:password@host:5432/database`.

The management command defaults to development settings. Run:

```bash
python manage.py migrate
python manage.py runserver
```

## Production

Use the production settings explicitly and provide a strong, unique SECRET_KEY,
DATABASE_URL and comma-separated ALLOWED_HOSTS (hostnames without schemes).
DEBUG is always disabled. Serve the application over HTTPS; secure cookies
and HTTP-to-HTTPS redirects are enabled. Enable HSTS only after verifying HTTPS
coverage; SECURE_HSTS_SECONDS defaults to zero, and subdomain/preload settings
are opt-in.

```bash
export DJANGO_SETTINGS_MODULE=todolist.settings.production
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
uvicorn todolist.asgi:application --host 127.0.0.1 --port 8443 --ssl-keyfile /path/to/key.pem --ssl-certfile /path/to/cert.pem
```

Use a process supervisor and arrange static file serving separately from
Uvicorn. If using a TLS-terminating proxy instead, configure Django's trusted
proxy SSL header only after ensuring that the proxy strips untrusted incoming
forwarded headers. Do not expose the development server publicly.

## Install using Docker image
Coming soon.

## Running tests
This project uses pytest for testing. To run all the tests:
```bash
(venv) $ pytest -v
```
If all the tests pass then you're good to go.
