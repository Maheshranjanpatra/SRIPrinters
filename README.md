# SRI Printers

SRI Printers is a Flask application for a neighbourhood stationery and services
shop. It provides a database-backed stationery catalogue, a browser cart that
prepares a WhatsApp order request, database-managed service requests, contact
information, and an administrator dashboard.

## Supported functionality

- Public stationery catalogue with search, categories and sorting.
- Browser-only cart with estimated totals and a WhatsApp message.
- Database-managed business services and customer service requests.
- Admin product, inventory, category, service, order and settings management.
- Historical stationery order and payment records.
- Telegram notifications for supported order events.
- Maintenance mode and administrator audit logging.

The current stationery cart does not create a database order, reserve stock,
deduct inventory, collect customer name/phone in a checkout form, or process
payment. The customer chooses whether to send the prepared WhatsApp message.

The application does not currently provide an online Print Studio, document
upload workflow, demo payment gateway, live payment integration, or invoice
generation.

## Requirements

- Python 3.10 or newer.
- A writable local `instance/` directory for the default SQLite database.
- A PostgreSQL or MySQL database is optional for deployment.

## Local setup

```bash
python -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and configure at least:

- `SECRET_KEY`
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD_HASH`
- `DATABASE_URL` if not using the default SQLite database

Generate a password hash with:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your password'))"
```

The application checks for `ADMIN_PASSWORD_HASH` in production mode. A legacy
`ADMIN_PASSWORD` plaintext fallback remains available for transition purposes,
but deployments should prefer the hash-only configuration and remove the
plaintext value once the environment is updated.

## Database setup

For the default SQLite database:

```bash
flask --app run.py db upgrade
```

For a dedicated test database, set `DATABASE_URL` to a separate SQLite or
database URL before running migrations. Do not run destructive database
commands against production data.

The migration history is preserved, including historical Print tables and
payment records. The active application does not expose Print routes or
process historical Print payments.

## Run locally

```bash
flask --app run.py run
```

Or:

```bash
python run.py
```

The default address is `http://127.0.0.1:5000`.

## Tests

```bash
python -m unittest discover -s tests -v
```

For syntax and import checks:

```bash
python -m compileall app config.py run.py
python -c "from app import create_app; print('Application import successful')"
flask --app run.py routes
```

## Development seeding

`seed_demo_products.py` inserts sample stationery products and inventory. It is
for development/testing only. Review it before running and never run it against
production data unintentionally.

## Product images

Product images are stored in `storage/product_images/` by default. Set
`PRODUCT_IMAGES_FOLDER` to another writable path when needed. The public
`/product-images/<filename>` route serves validated files from that directory.

## Telegram notifications

Set `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, and
`TELEGRAM_ORDER_NOTIFICATIONS=true` to enable supported notifications. Missing
configuration is handled without creating a database order failure.

## Deployment

Use a production WSGI server, a persistent database, HTTPS, and a durable
storage path for product images. Example:

```bash
gunicorn --bind 0.0.0.0:8000 run:app
```

Set `SESSION_COOKIE_SECURE=true` behind HTTPS. Keep `SECRET_KEY`,
administrator credentials and Telegram tokens outside source control.
