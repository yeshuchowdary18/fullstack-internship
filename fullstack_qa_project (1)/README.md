# Full-Stack Q&A (Flask + SQLite)

A simple Quora-like Q&A web app built during an internship project.
This is a minimal, educational project suitable for uploading to GitHub.

## Features
- Register / Login (simple)
- Post questions
- View questions
- Post answers
- SQLite database (file-based)

## Tech stack
- Python 3.8+
- Flask
- SQLite (built-in)

## Setup (local)
1. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize the database (first run):
   ```bash
   flask --app app init-db
   ```
4. Run the app:
   ```bash
   flask --app app run
   ```
5. Open http://127.0.0.1:5000

## Notes and improvements
- This is a learning/demo project. For production, add stronger auth, input sanitization, CSRF protection, and use SQLAlchemy or an ORM.
- Consider deploying to Render/Heroku and using environment variables for secrets.
