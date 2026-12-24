# Django Shopping Site

A small Django shopping application with accounts, product search and
categories, product details and inventory, user carts, checkout, and order
history.

## Requirements

- Python 3.11+
- pip

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Configure environment variables. Copy `.env.example` and export the values in
   your shell (the project does not load `.env` files automatically):

   ```bash
   cp .env.example .env
   set -a
   source .env
   set +a
   ```

   For production, set `DJANGO_SECRET_KEY` to a secure random value and set
   `DATABASE_URL` to a PostgreSQL or other supported database URL.

4. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/.

## Environment variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key | Local development key |
| `DATABASE_URL` | Database connection URL | `sqlite:///db.sqlite3` |
| `DEBUG` | Enable Django debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated allowed host names | Render hostname plus localhost |
