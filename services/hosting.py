"""Public practice sessions and a separate, password-protected hosted workspace."""

from datetime import timedelta
import hmac
from pathlib import Path
import secrets
import sqlite3
import time
from urllib.parse import urlsplit
from uuid import uuid4

from flask import current_app, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash


class UsageLimitError(Exception):
    pass


def is_owner():
    return not current_app.config["HOSTED"] or session.get("workspace_owner") is True


def data_paths():
    if is_owner():
        return current_app.config["PROFILE_PATH"], current_app.config["CONTACTS_PATH"]
    if "practice_id" not in session:
        session["practice_id"] = uuid4().hex
        session.permanent = True
    # The signed session, not a query parameter or posted ID, chooses storage.
    directory = Path(current_app.config["DATA_DIR"]) / "practice" / session["practice_id"]
    return directory / "profile.json", directory / "contacts.sqlite3"


def storage_label():
    if not current_app.config["HOSTED"]:
        return "Saved on this computer"
    return "Saved in your private workspace" if is_owner() else "Practice data for this browser session"


def reserve_usage(scope, limit, window_seconds):
    """Atomically cap attempts across production workers, including failed calls."""
    path = Path(current_app.config["DATA_DIR"]) / "usage.sqlite3"
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    bucket = int(time.time() // window_seconds)
    with sqlite3.connect(path, timeout=3) as database:
        database.execute("CREATE TABLE IF NOT EXISTS usage (scope TEXT, bucket INTEGER, count INTEGER, PRIMARY KEY(scope,bucket))")
        row = database.execute(
            "INSERT INTO usage VALUES (?,?,1) ON CONFLICT(scope,bucket) DO UPDATE SET count=count+1 WHERE count < ? RETURNING count",
            (scope, bucket, limit),
        ).fetchone()
        if row is None:
            raise UsageLimitError("This workspace's request limit has been reached. Please try again later.")
        database.execute("DELETE FROM usage WHERE scope=? AND bucket < ?", (scope, bucket - 2))


def reserve_live_search():
    if current_app.config["HOSTED"]:
        reserve_usage("live-minute", 3, 60)
        reserve_usage("live-day", current_app.config["LIVE_SEARCH_DAILY_LIMIT"], 86400)


def configure_hosting(app):
    if app.config["HOSTED"] and not app.config["SECRET_KEY"]:
        raise RuntimeError("APP_SECRET_KEY is required for hosted session isolation.")
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

    @app.context_processor
    def hosting_context():
        return {"hosted": app.config["HOSTED"], "workspace_owner": is_owner(), "storage_persistent": app.config["STORAGE_PERSISTENT"]}

    @app.before_request
    def protect_hosted_requests():
        if not app.config["HOSTED"]:
            return None
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            origin = request.headers.get("Origin")
            if origin and urlsplit(origin).netloc != request.host:
                return jsonify({"error": "Use the app from its own website to make changes."}), 403
        payload = request.get_json(silent=True)
        if not is_owner() and isinstance(payload, dict):
            if request.path == "/api/discover" and payload.get("mode") == "live":
                return jsonify({"error": "Open your private workspace to use live discovery. Public practice uses fictional examples."}), 401
            if request.path == "/api/contacts" and request.method == "POST" and payload.get("mode") == "live":
                return jsonify({"error": "Real contacts belong in your private workspace. Use a fictional practice contact here."}), 401

    @app.after_request
    def response_protection(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if app.config["HOSTED"]:
            response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
            if not request.path.startswith("/static/"):
                response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(UsageLimitError)
    def limit_error(error):
        return jsonify({"error": str(error)}), 429

    @app.get("/healthz")
    def health():
        return jsonify({"status": "ok"})

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if is_owner():
            return redirect(url_for("index"))
        token = session.setdefault("login_csrf", secrets.token_urlsafe(32))
        error = None
        status = 200
        if request.method == "POST":
            if not hmac.compare_digest(request.form.get("csrf_token", ""), token):
                error, status = "Refresh this page and try signing in again.", 400
            elif not app.config["WORKSPACE_PASSWORD_HASH"]:
                error, status = "The private workspace is awaiting secure setup. The public demo is available.", 503
            else:
                reserve_usage("login:" + (request.remote_addr or "unknown"), 8, 600)
                if check_password_hash(app.config["WORKSPACE_PASSWORD_HASH"], request.form.get("password", "")):
                    session.clear()
                    session["workspace_owner"] = True
                    session.permanent = True
                    return redirect(url_for("index"))
                error, status = "That workspace password was not recognized.", 401
        return render_template("login.html", csrf_token=token, error=error), status

    @app.post("/logout")
    def logout():
        if not app.config["HOSTED"]:
            return redirect(url_for("index"))
        session.clear()
        return redirect(url_for("index"))
