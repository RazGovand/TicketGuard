import os
import re
import sqlite3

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

from flask_wtf.csrf import CSRFProtect
from database import get_db_connection, init_db
from tickets import create_ticket_blueprint


load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

encryption_key = os.environ["ENCRYPTION_KEY"]

cipher = Fernet(encryption_key.encode())

csrf = CSRFProtect(app)

DUMMY_PASSWORD_HASH = generate_password_hash(
    os.urandom(32).hex()
)


# Login protection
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

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not re.fullmatch(
            r"[A-Za-z0-9_]{3,20}", username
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


# Secure login
@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:

        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        if (
            not re.fullmatch(
                r"[A-Za-z0-9_]{3,20}", username
            )
            or not 8 <= len(password) <= 128
        ):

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
            stored_hash, password
        )

        if user is None or not password_valid:

            flash(
                "Invalid username or password.",
                "error login-error"
            )

            return redirect(url_for("login"))

        session.clear()

        session.permanent = True

        session["user_id"] = user["id"]
        session["username"] = user["username"]

        flash(
            "Logged in successfully!",
            "success"
        )

        return redirect(url_for("dashboard"))

    return render_template("login.html")


# Personal student dashboard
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
                    CASE WHEN status = 'Open' THEN 1 END
                ) AS open_tickets,
                COUNT(
                    CASE WHEN status = 'Closed' THEN 1 END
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
                    created_at, '+3 hours'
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

    flash(
        "Logged out successfully!",
        "success"
    )

    return redirect(url_for("login"))


# Register ticket management routes
app.register_blueprint(
    create_ticket_blueprint(cipher, login_required)
)


if __name__ == "__main__":

    init_db()

    app.run(debug=False)