# DMS Data Collection

This was my final project for CS50: a small Flask app for collecting and viewing daily outreach and complex-care metrics by borough and team role.

This repo is intentionally presented as a working prototype/learning lab, not production-ready enterprise software. The goal is to keep the original experiment understandable, runnable, and safe to share publicly.

## Project Presentation

I also recorded a short video presentation of the final CS50 project:

[Watch the project presentation on YouTube](https://www.youtube.com/watch?v=27DcfHjzQnk)

## What It Does

- Lets users register, log in, and choose a borough.
- Records daily outreach metrics for HARP, OES, and TCC teams.
- Records daily complex-care metrics for Adult Home, Complex Care, DHS/SNC, and General Population teams.
- Shows borough-specific and city-wide tables.
- Displays a simple enrollment chart using Chart.js.

## Tech Stack

- Python
- Flask
- CS50 SQL library
- SQLite by default
- Bootstrap and Chart.js from CDNs

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
flask --app application run
```

Then open the local URL Flask prints in your terminal.

The app defaults to the included `dms.db` SQLite database. For a custom database, set `DATABASE_URL`:

```bash
export DATABASE_URL=sqlite:///dms.db
```

## Demo Data

The included `dms.db` contains sample project data only. Usernames have been changed to demo accounts, and all demo accounts use the password:

```text
demo123
```

The database schema is also included in `schema.sql` for reference.

## Environment Variables

See `.env.example` for optional local settings.

- `DATABASE_URL`: database connection string. Defaults to `sqlite:///dms.db`.
- `SECRET_KEY`: Flask secret key. The project has a development fallback so it can run locally, but deployed versions should set their own value.

## Public-Readiness Notes

- Removed hardcoded database credentials from the app code.
- Added `.env.example` to show required/optional environment variables without exposing secrets.
- Added `.gitignore` for local environment files, Python cache files, and local database artifacts.
- Sanitized the bundled SQLite database so it contains demo users and sample data only.

This is a working prototype/learning lab with clear documentation and safe public data.
