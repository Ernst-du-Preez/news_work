# Setup Instructions

## Quick Start

1. Install dependencies:
```bash
pip install djangorestframework djangorestframework-simplejwt
```

2. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

3. Set up groups and permissions:
```bash
python manage.py setup_groups
```

4. Create test data (optional):
```bash
python manage.py shell
```

Then paste the code from README.md "Creating Test Data" section.

5. Run tests:
```bash
python manage.py test
```

6. Start server:
```bash
python manage.py runserver
```

Access at: http://127.0.0.1:8000/

## Database Configuration

The project uses SQLite by default. To use MariaDB, update the DATABASES setting in settings.py.

## Optional: Twitter Integration

Install python-dotenv and create a .env file with your Twitter API credentials.
