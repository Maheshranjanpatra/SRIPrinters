# SRI Printers

A small Flask shop and stationery catalogue for SRI Printers.

## Environment variables

- `SECRET_KEY`
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD_HASH`
- `DATABASE_URL` (required in production; pooled Neon Postgres URL)
- `TRUST_PROXY` (set to `true` only behind a trusted reverse proxy)
- `B2_KEY_ID`
- `B2_APPLICATION_KEY`
- `B2_BUCKET_NAME`
- `B2_REGION`
- `B2_ENDPOINT`

Generate a password hash:

```bash
python -c "from werkzeug.security import generate_password_hash as g; print(g(input('Password: ')))"
```

## Local setup

```bash
python -m venv venv
venv/bin/pip install -r requirements.txt
flask --app run.py db upgrade
python seed.py
venv/bin/python run.py
```

Local development may use SQLite. Set `DATABASE_URL` to a pooled Neon Postgres URL in production.

Static assets are served by Flask from `app/static/`. Uploaded images use a private Backblaze B2 bucket through the S3-compatible API and are exposed through the `/media/<key>` route.

## Production

Run the app with:

```bash
gunicorn run:app
```
