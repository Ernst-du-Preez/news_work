# Django News Publishing Platform

A Django application for news publishing with role-based access control, article approval workflow, and RESTful API.

## Features

- User management with three roles (Reader, Editor, Journalist)
- Article approval workflow with email notifications
- Publisher management and subscriptions
- RESTful API with JWT authentication
- Optional Twitter/X integration

## Setup Instructions

### Option 1: Virtual Environment Setup

1. Create and activate virtual environment:

Windows:
```
python -m venv venv
venv\Scripts\activate
```

Linux/Mac:
```
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. Set up environment variables (optional for Twitter):

Create a .env file in the project root:
```
TWITTER_API_KEY=your_key_here
TWITTER_API_SECRET=your_secret_here
TWITTER_ACCESS_TOKEN=your_token_here
TWITTER_ACCESS_SECRET=your_secret_here
```

4. Run migrations:
```
python manage.py migrate
python manage.py setup_groups
```

5. Create superuser:
```
python manage.py createsuperuser
```

6. Run development server:
```
python manage.py runserver
```

Access at: http://127.0.0.1:8000/

### Option 2: Docker Setup

1. Build the Docker image:
```
docker build -t news-platform .
```

2. Run the container:
```
docker run -p 8000:8000 news-platform
```

Access at: http://localhost:8000/

#### Docker with Environment Variables

```
docker run -p 8000:8000 \
  -e TWITTER_API_KEY=your_key \
  -e TWITTER_API_SECRET=your_secret \
  -e TWITTER_ACCESS_TOKEN=your_token \
  -e TWITTER_ACCESS_SECRET=your_secret \
  news-platform
```

## Testing

Run the test suite:
```
python manage.py test
```

All 20 tests should pass.

## Documentation

Sphinx documentation is available in the `docs/_build/html/` directory.

To rebuild documentation:
```
cd docs
make html
```

Open `docs/_build/html/index.html` in a browser.

## API Usage

### Get JWT Token

```
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"your_username","password":"your_password"}'
```

### Use Token

```
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://127.0.0.1:8000/api/v1/articles/
```

## Environment Variables

The application uses the following optional environment variables:

- `TWITTER_API_KEY` - Twitter API key
- `TWITTER_API_SECRET` - Twitter API secret
- `TWITTER_ACCESS_TOKEN` - Twitter access token
- `TWITTER_ACCESS_SECRET` - Twitter access secret

To obtain Twitter API credentials:
1. Go to https://developer.twitter.com/
2. Create a developer account
3. Create a new app
4. Generate API keys and tokens
5. Add them to your .env file

**Note**: Twitter integration is optional. The app works without it.

## Security Notes

- Never commit .env files to Git (.gitignore excludes them)
- Never commit database files
- Change SECRET_KEY for production
- Set DEBUG=False in production
- Use environment variables for all secrets

## Project Structure

```
news_project/
├── news_app/          # Main application
├── news_project/      # Project settings
├── docs/              # Sphinx documentation
├── requirements.txt   # Dependencies
├── Dockerfile         # Docker configuration
└── README.md          # This file
```

## License

Educational project for Django development.
