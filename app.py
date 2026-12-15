"""Main Flask application for the Ingawe Enterprise website."""

import hmac
import os
import secrets

from dotenv import load_dotenv
from flask import (
    Flask, abort, flash, redirect, render_template, request, session, url_for,
)

import database

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "").lower() in {"1", "true", "yes"},
)
ADMIN_PASSWORD = os.environ.get("INGAWE_ADMIN_PASSWORD")


def csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": csrf_token}


def valid_csrf():
    submitted = request.form.get("csrf_token", "")
    expected = session.get("_csrf_token", "")
    return bool(submitted and expected and hmac.compare_digest(submitted, expected))


database.init_db()


@app.route("/")
def home():
    return render_template("index.html", active_page="home")


@app.route("/about")
def about():
    return render_template("about.html", active_page="about")


@app.route("/services")
def services():
    return render_template("services.html", active_page="services")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        if not valid_csrf():
            abort(400, description="The form session expired. Please reload and try again.")
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not name or not email or not message:
            flash("Please fill in your name, email, and message.", "error")
            return redirect(url_for("contact"))
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("contact"))
        database.save_message(name, email, phone, subject, message)
        flash("Thank you! Your message has been sent to Ingawe Enterprise.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html", active_page="contact")


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not ADMIN_PASSWORD:
        return render_template("admin.html", authenticated=False, admin_configured=False, messages=[], active_page=""), 503
    if request.method == "POST":
        if not valid_csrf():
            abort(400, description="The form session expired. Please reload and try again.")
        entered_password = request.form.get("password", "")
        if hmac.compare_digest(entered_password, ADMIN_PASSWORD):
            session["admin_authenticated"] = True
            return redirect(url_for("admin"))
        flash("Incorrect password.", "error")
        return redirect(url_for("admin"))
    authenticated = session.get("admin_authenticated") is True
    messages = database.get_all_messages() if authenticated else []
    return render_template("admin.html", authenticated=authenticated, admin_configured=True, messages=messages, active_page="")


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    if not valid_csrf():
        abort(400, description="The form session expired. Please reload and try again.")
    session.pop("admin_authenticated", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "false").lower() in {"1", "true", "yes"}
    app.run(debug=debug)
