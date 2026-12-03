# CampusDesk — Student Roster CRUD App (Lab 08)

**Student:** Abdul Basit  
**Roll Number:** `24-ST-022`  
**Course Lab:** Lab 08 — Flask & SQLite Full CRUD Web Application

CampusDesk is a server-rendered Flask + SQLite student roster management application featuring a custom Emerald & Warm Paper UI, cohort filtering, search, roll-number uniqueness validation, CSRF-protected forms, and persistent local database storage.

## Key Features

- **Roster Overview & KPIs:** View total enrolled students, filtered results count, and active semester cohorts.
- **Search & Cohort Filtering:** Search across roll numbers (`24-ST-022`), student names, semesters, or emails, and filter quickly by semester pills.
- **Full CRUD Workflow:**
  - **Create:** Enroll new students with validation for required fields, unique roll numbers, and email formatting.
  - **Read:** Inspect full student profile details, timestamps, and academic remarks.
  - **Update:** Edit existing student records with automatic `updated_at` timestamp tracking.
  - **Delete:** Confirm before permanently removing a student record.
- **CSRF Protection:** Session-backed CSRF token verification on all `POST` requests.
- **Automatic SQLite Seeding:** Creates `instance/student_roster.db` and seeds 4 sample Software Technology student profiles on first launch.

## Project Structure

```text
.
├── app.py                  # Flask application factory, CSRF guard, validation, and routes
├── storage.py              # SQLite connection management, schema setup, and CRUD queries
├── requirements.txt        # Python dependencies (Flask 3.x)
├── static/
│   └── app.css             # Custom CampusDesk Emerald & Warm Paper stylesheet
├── templates/
│   ├── layout.html         # Base layout with navigation and student badge
│   ├── roster.html         # Student roster table, KPIs, search, and semester chips
│   ├── student_form.html   # Create / Edit student enrollment form
│   ├── student_profile.html# Individual student detail view
│   ├── confirm_delete.html # Deletion confirmation screen
│   └── error.html          # Styled 400 / 404 error page
└── tests/
    └── test_app.py         # Automated CRUD, validation, CSRF, and filter tests
```

## Run Locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

For development auto-reload, set `FLASK_DEBUG=1` before starting `app.py`. Set a private `SECRET_KEY` environment variable in production.

## Run Tests

```bash
python -m unittest discover -s tests -v
```
