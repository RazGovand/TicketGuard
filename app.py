import os
import re
import sqlite3
import logging

from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from dotenv import load_dotenv
from cryptography.fernet import Fernet

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.exceptions import HTTPException
from flask_wtf.csrf import CSRFProtect

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from database import get_db_connection, init_db
from tickets import create_ticket_blueprint


load_dotenv()

app = Flask(__name__)


# Secure application configuration

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

app.config["DEBUG"] = False

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = False

app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

app.config["SECURITY_HEADERS_ENABLED"] = True


# Encryption configuration

encryption_key = os.environ["ENCRYPTION_KEY"]

cipher = Fernet(encryption_key.encode())


# CSRF protection

csrf = CSRFProtect(app)


# Login rate limiting

app.config["LOGIN_RATE_LIMIT_ENABLED"] = True

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://"
)


# Dummy password hash to reduce timing differences

DUMMY_PASSWORD_HASH = generate_password_hash(
    os.urandom(32).hex()
)


# Safe security logging

security_logger = logging.getLogger("ticketguard.security")

security_logger.setLevel(logging.INFO)

security_logger.propagate = False

if not security_logger.handlers:

    handler = logging.StreamHandler()

    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )
    )

    security_logger.addHandler(handler)


# Disable default request logging to avoid recording
# raw URLs and query parameters.

logging.getLogger("werkzeug").setLevel(logging.ERROR)

logging.getLogger("flask_wtf.csrf").setLevel(logging.WARNING)


# Authentication decorator

def login_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if "user_id" not in session:

            flash(
                "Please log in to access your account.",
                "error"
            )

            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


# Homepage

@app.route("/")
def home():

    return render_template("index.html")


# Secure registration

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not re.fullmatch(
            r"[A-Za-z0-9_]{3,20}",
            username
        ):

            flash(
                "Username must contain 3-20 letters, numbers or underscores.",
                "error username-error"
            )

            return redirect(url_for("register"))

        if not 8 <= len(password) <= 128:

            flash(
                "Password must contain 8-128 characters.",
                "error password-error"
            )

            return redirect(url_for("register"))

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error mismatch-error"
            )

            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        try:

            conn.execute(
                """
                INSERT INTO users
                (username, password_hash)
                VALUES (?, ?)
                """,
                (username, password_hash)
            )

            conn.commit()

        except sqlite3.IntegrityError:

            flash(
                "Username is already taken.",
                "error username-error"
            )

            return redirect(url_for("register"))

        finally:

            conn.close()

        flash(
            "Account created successfully!",
            "success"
        )

        return redirect(url_for("register"))

    return render_template("register.html")


# Secure login with rate limiting

@app.route("/login", methods=["GET", "POST"])
@limiter.limit(
    "5 per minute",
    methods=["POST"],
    exempt_when=lambda: not app.config["LOGIN_RATE_LIMIT_ENABLED"]
)
def login():

    if "user_id" in session:

        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        if (
            not re.fullmatch(
                r"[A-Za-z0-9_]{3,20}",
                username
            )
            or not 8 <= len(password) <= 128
        ):

            security_logger.warning(
                "Authentication rejected: invalid input"
            )

            flash(
                "Invalid username or password.",
                "error login-error"
            )

            return redirect(url_for("login"))

        conn = get_db_connection()

        try:

            user = conn.execute(
                """
                SELECT id, username, password_hash
                FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

        finally:

            conn.close()

        stored_hash = (
            user["password_hash"]
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        password_valid = check_password_hash(
            stored_hash,
            password
        )

        if user is None or not password_valid:

            security_logger.warning(
                "Authentication failed"
            )

            flash(
                "Invalid username or password.",
                "error login-error"
            )

            return redirect(url_for("login"))

        session.clear()

        session.permanent = True

        session["user_id"] = user["id"]

        session["username"] = user["username"]

        security_logger.info(
            "Authentication successful"
        )

        flash(
            "Logged in successfully!",
            "success"
        )

        return redirect(url_for("dashboard"))

    return render_template("login.html")


# Student dashboard

@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]

    conn = get_db_connection()

    try:

        statistics = conn.execute(
            """
            SELECT
                COUNT(*) AS total,

                COUNT(
                    CASE WHEN status = 'Open'
                    THEN 1 END
                ) AS open_tickets,

                COUNT(
                    CASE WHEN status = 'Closed'
                    THEN 1 END
                ) AS closed_tickets

            FROM tickets

            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        recent_tickets = conn.execute(
            """
            SELECT
                id,
                title,
                status,
                datetime(
                    created_at,
                    '+3 hours'
                ) AS created_at

            FROM tickets

            WHERE user_id = ?

            ORDER BY tickets.created_at DESC, id DESC

            LIMIT 5
            """,
            (user_id,)
        ).fetchall()

    finally:

        conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        total_tickets=statistics["total"],
        open_tickets=statistics["open_tickets"],
        closed_tickets=statistics["closed_tickets"],
        recent_tickets=recent_tickets
    )


# Secure logout

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    security_logger.info(
        "User logged out"
    )

    flash(
        "Logged out successfully!",
        "success"
    )

    return redirect(url_for("login"))


# Ticket management routes

app.register_blueprint(
    create_ticket_blueprint(
        cipher,
        login_required
    )
)


# Reusable secure error messages

ERROR_MESSAGES = {

    400: (
        "Bad Request",
        "Your request could not be processed. "
        "Please return to the website and try again."
    ),

    403: (
        "Access Forbidden",
        "You do not have permission to access "
        "this resource."
    ),

    404: (
        "Page Not Found",
        "The requested page could not be found "
        "or is unavailable."
    ),

    405: (
        "Method Not Allowed",
        "This action is not supported for "
        "the requested page."
    ),

    429: (
        "Too Many Requests",
        "Too many login attempts. Please wait "
        "a minute before trying again."
    ),

    500: (
        "Internal Server Error",
        "Something went wrong. Please try "
        "again later."
    )

}


# Secure HTTP error handler

@app.errorhandler(HTTPException)
def handle_http_error(error):

    error_code = error.code or 500

    error_title, error_message = ERROR_MESSAGES.get(
        error_code,
        (
            "Request Error",
            "Your request could not be completed."
        )
    )

    security_logger.warning(
        "HTTP request rejected | status=%s",
        error_code
    )

    response = error.get_response()

    response.set_data(
        render_template(
            "error.html",
            error_code=error_code,
            error_title=error_title,
            error_message=error_message
        )
    )

    response.content_type = "text/html; charset=utf-8"

    return response


# Unexpected internal error handler

@app.errorhandler(Exception)
def handle_unexpected_error(error):

    if isinstance(error, HTTPException):

        return handle_http_error(error)

    security_logger.error(
        "Unexpected application error | status=500"
    )

    return render_template(
        "error.html",
        error_code=500,
        error_title="Internal Server Error",
        error_message=(
            "Something went wrong. "
            "Please try again later."
        )
    ), 500


# Security response headers

@app.after_request
def add_security_headers(response):

    if app.config["SECURITY_HEADERS_ENABLED"]:

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "object-src 'none'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["X-Content-Type-Options"] = "nosniff"

    return response


# Application startup

if __name__ == "__main__":

    init_db()

    app.run(debug=False)