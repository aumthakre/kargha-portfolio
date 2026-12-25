import os
import re
import secrets
import sqlite3
from pathlib import Path
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

app = Flask(__name__, instance_relative_config=True)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", secrets.token_hex(32)), DATABASE=os.environ.get("DATABASE", str(Path(app.instance_path) / "studio.sqlite3")))
HOSTED = bool(os.environ.get("VERCEL")) or os.environ.get("LOCAL_DEMO") != "1"
if not HOSTED:
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def init_db():
    db().execute("""CREATE TABLE IF NOT EXISTS inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, email TEXT NOT NULL, company TEXT NOT NULL,
        interest TEXT NOT NULL, message TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'New', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    db().commit()

@app.before_request
def prepare():
    if HOSTED:
        if request.path == "/enquire" or request.path.startswith("/studio/"):
            abort(404)
        return
    init_db()
    session.setdefault("csrf", secrets.token_urlsafe(32))

def check_csrf():
    if not secrets.compare_digest(session.get("csrf", ""), request.form.get("csrf", "")):
        abort(400)

@app.get("/")
def home():
    return render_template("index.html", old=session.pop("old", {}) if not HOSTED else {}, hosted=HOSTED)

@app.post("/enquire")
def enquire():
    check_csrf()
    data = {key: request.form.get(key, "").strip() for key in ("name", "email", "company", "interest", "message")}
    errors = []
    if not 2 <= len(data["name"]) <= 100:
        errors.append("Please enter your name (2–100 characters).")
    if len(data["email"]) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        errors.append("Please enter a valid email address.")
    if len(data["company"]) > 120:
        errors.append("Company must be 120 characters or fewer.")
    if data["interest"] not in ("Custom fabrics", "Home textiles", "Sampling", "Something else"):
        errors.append("Please choose an area of interest.")
    if not 10 <= len(data["message"]) <= 2000:
        errors.append("Please tell us a little more (10–2000 characters).")
    if errors:
        session["old"] = data
        for error in errors:
            flash(error, "error")
        return redirect(url_for("home", _anchor="contact"))
    db().execute("INSERT INTO inquiries (name, email, company, interest, message) VALUES (?, ?, ?, ?, ?)", tuple(data.values()))
    db().commit()
    flash("Your enquiry was saved in this local demo. No email was sent.", "success")
    return redirect(url_for("home", _anchor="contact"))

@app.get("/studio/inquiries")
def inquiries():
    rows = db().execute("SELECT * FROM inquiries ORDER BY id DESC").fetchall()
    return render_template("inquiries.html", inquiries=rows)

@app.post("/studio/inquiries/<int:inquiry_id>/review")
def review(inquiry_id):
    check_csrf()
    result = db().execute("UPDATE inquiries SET status = 'Reviewed' WHERE id = ?", (inquiry_id,))
    db().commit()
    if not result.rowcount:
        abort(404)
    return redirect(url_for("inquiries"))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
