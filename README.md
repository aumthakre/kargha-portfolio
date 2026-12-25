# Kargha — textile studio concept

A fictional Indian textile studio portfolio with a local enquiry workflow. Built as a freelance portfolio example, not a real business. The artwork is CSS-generated and requires no external services.

## Run locally
From this folder, create a virtual environment and install the dependency:
```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
LOCAL_DEMO=1 .venv/bin/python app.py
```
Open http://127.0.0.1:5000. Stop the server with Ctrl-C. Enquiries appear at /studio/inquiries and can be marked reviewed. The SQLite database is created at instance/studio.sqlite3 and persists between restarts. No email is sent.

## Tests
```sh
LOCAL_DEMO=1 .venv/bin/python -m unittest discover -s tests -v
```
Tests use separate temporary databases.

## Structure
- app.py: Flask routes, validation and SQLite persistence
- templates/: portfolio and local inbox
- static/: responsive styling and textile illustrations
- tests/: backend tests

## Scope
The local demo is bound to loopback. Its inbox is unauthenticated and no email is sent. Do not use real customer information in the demo. By default and on Vercel, the portfolio runs as a read-only preview: the enquiry form and inbox are disabled and no database is opened. A real online enquiry workflow would require durable storage, authentication, privacy protections and production hardening.
