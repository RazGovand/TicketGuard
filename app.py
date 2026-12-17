import os
import re
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from cryptography.fernet import Fernet
from werkzeug.security import generate_password_hash
from flask_wtf.csrf import CSRFProtect
from database import get_db_connection, init_db

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

encryption_key = os.environ["ENCRYPTION_KEY"]
cipher = Fernet(encryption_key.encode())

csrf = CSRFProtect(app)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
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
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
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

        flash("Account created successfully!", "success")
        return redirect(url_for("register"))

    return render_template("register.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=False)