# Kargha — textile studio concept

A fictional Indian textile studio portfolio with a local enquiry workflow. Built as a freelance portfolio example, not a real business. The artwork is CSS-generated and requires no external services.

## Run locally
From this folder, create a virtual environment and install the dependency:
```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```
Open http://127.0.0.1:5000. Stop the server with Ctrl-C. Enquiries appear at /studio/inquiries and can be marked reviewed. The SQLite database is created at instance/studio.sqlite3 and persists between restarts. No email is sent.

## Tests
```sh
.venv/bin/python -m unittest discover -s tests -v
```
Tests use separate temporary databases.

## Structure
- app.py: Flask routes, validation and SQLite persistence
- templates/: portfolio and local inbox
- static/: responsive styling and textile illustrations
- tests/: backend tests

## Scope
This is a local demo, bound to loopback. The inbox is unauthenticated; no email delivery, spam controls, production server or deployment configuration is included. Do not expose it publicly without adding authentication, privacy protections and production hardening. Set SECRET_KEY in the environment to keep sessions across restarts; otherwise a new key is generated each time. Do not use real customer information in the demo.
