import os
import re
import secrets
import pytest
import database

from cryptography.fernet import Fernet
from werkzeug.security import check_password_hash


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "SECRET_KEY",
        os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    )

    monkeypatch.setenv(
        "ENCRYPTION_KEY",
        Fernet.generate_key().decode()
    )

    monkeypatch.setattr(
        database,
        "DATABASE",
        tmp_path / "test_ticketguard.db"
    )

    from app import app, limiter

    monkeypatch.setitem(app.config, "TESTING", True)

    monkeypatch.setitem(
        app.config,
        "LOGIN_RATE_LIMIT_ENABLED",
        True
    )

    database.init_db()

    # Reset rate limiting before each test.
    limiter.reset()

    try:
        with app.test_client() as test_client:
            yield test_client

    finally:
        # Prevent login attempts from affecting other tests.
        limiter.reset()


def register(client, username, password, confirm_password):
    response = client.get("/register")

    token = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    ).group(1)

    return client.post(
        "/register",
        data={
            "username": username,
            "password": password,
            "confirm_password": confirm_password,
            "csrf_token": token
        },
        follow_redirects=True
    )


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_registration_page(client):
    response = client.get("/register")
    assert response.status_code == 200


def test_successful_registration(client):
    response = register(
        client,
        "teststudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    assert b"Account created successfully!" in response.data


def test_password_hashing(client):
    password = "TestPassword123!"

    register(client, "hashstudent", password, password)

    conn = database.get_db_connection()

    user = conn.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        ("hashstudent",)
    ).fetchone()

    conn.close()

    assert user is not None
    assert user["password_hash"] != password
    assert check_password_hash(user["password_hash"], password)


def test_invalid_username(client):
    response = register(
        client,
        "student@123",
        "TestPassword123!",
        "TestPassword123!"
    )

    assert b"Username must contain" in response.data


def test_short_password(client):
    response = register(
        client,
        "teststudent",
        "abc",
        "abc"
    )

    assert b"Password must contain" in response.data


def test_password_mismatch(client):
    response = register(
        client,
        "teststudent",
        "TestPassword123!",
        "DifferentPassword123!"
    )

    assert b"Passwords do not match." in response.data


def test_duplicate_username(client):
    register(
        client,
        "teststudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    response = register(
        client,
        "teststudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    assert b"Username is already taken." in response.data


def test_csrf_protection(client):
    response = client.post(
        "/register",
        data={
            "username": "teststudent",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    assert response.status_code == 400