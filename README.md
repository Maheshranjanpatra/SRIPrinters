# SRI Printers

Flask application for public print submissions and a lightweight stationery
shop. It uses SQLAlchemy, Flask-Migrate, vanilla JavaScript, and server-side
payment/order validation.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `SECRET_KEY`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD_HASH` in `.env`.
Production must not use `ADMIN_PASSWORD`. Generate a hash with:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('replace-me'))"
```

## Database and development

```bash
export FLASK_APP=run.py
flask db upgrade
flask run
```

The default SQLite database is `instance/sri_printers.db`. Set `DATABASE_URL`
for PostgreSQL/MySQL/another SQLite location.

## Print document support

LibreOffice (`libreoffice` or `soffice`) is required for DOC/PPT page
counting. PDF and image page counting use Python libraries. Configure storage
directories and retention settings in `.env`.

## Payments

`PAYMENT_MODE=demo` enables the local simulated gateway. It must never be
described as bank-verified payment. A production payment-provider integration
must verify provider callbacks/server-side references and amounts before
marking a payment paid.

## Maintenance

Run file cleanup through the Flask CLI:

```bash
flask cleanup-files
```

Schedule it with cron or another process supervisor. It removes expired
print files, abandoned temporary uploads, and orphaned print files.

## Tests

```bash
PYTHONPATH=. venv/bin/python -m pytest -q
PYTHONPATH=. venv/bin/python -m compileall -q app tests migrations
```

Do not use production credentials or production data in tests.
