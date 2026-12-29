# SRI Printers

A small Flask shop and stationery catalogue for SRI Printers.

## Environment variables

- `SECRET_KEY`
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD_HASH`
- `DATABASE_URL` (required on Vercel; pooled Postgres URL)
- `BLOB_READ_WRITE_TOKEN` (Vercel Blob store)
- `VERCEL` (set automatically by Vercel)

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

Local development may use SQLite. Set `DATABASE_URL` to a pooled Postgres URL for Vercel.

## Vercel

Configure the environment variables above and the Vercel Postgres and Blob integrations. Static files are served from `public/static/`.
