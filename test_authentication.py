import re

from test_registration import client, register


def get_csrf_token(client, path):
    response = client.get(path)

    assert response.status_code == 200

    return re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    ).group(1)


def login(client, username, password):
    token = get_csrf_token(client, "/login")

    return client.post(
        "/login",
        data={
            "username": username,
            "password": password,
            "csrf_token": token
        },
        follow_redirects=True
    )


def create_test_user(client):
    register(
        client,
        "authstudent",
        "TestPassword123!",
        "TestPassword123!"
    )


def test_login_page(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_successful_login(client):
    create_test_user(client)

    response = login(
        client,
        "authstudent",
        "TestPassword123!"
    )

    assert response.status_code == 200
    assert b"Logged in successfully!" in response.data
    assert b"Welcome, authstudent!" in response.data

    with client.session_transaction() as session:
        assert "user_id" in session
        assert session["username"] == "authstudent"


def test_incorrect_password(client):
    create_test_user(client)

    response = login(
        client,
        "authstudent",
        "WrongPassword123!"
    )

    assert b"Invalid username or password." in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_nonexistent_user(client):
    response = login(
        client,
        "unknownstudent",
        "TestPassword123!"
    )

    assert b"Invalid username or password." in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_unauthenticated_dashboard(client):
    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_authenticated_dashboard(client):
    create_test_user(client)

    login(client, "authstudent", "TestPassword123!")

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"Welcome, authstudent!" in response.data


def test_secure_logout(client):
    create_test_user(client)

    login(client, "authstudent", "TestPassword123!")

    token = get_csrf_token(client, "/dashboard")

    response = client.post(
        "/logout",
        data={"csrf_token": token},
        follow_redirects=True
    )

    assert b"Logged out successfully!" in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session
        assert "username" not in session

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_login_csrf_protection(client):
    response = client.post(
        "/login",
        data={
            "username": "authstudent",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 400


def test_logout_csrf_protection(client):
    create_test_user(client)

    login(client, "authstudent", "TestPassword123!")

    response = client.post("/logout")

    assert response.status_code == 400

    with client.session_transaction() as session:
        assert "user_id" in session


def test_logout_get_method_blocked(client):
    response = client.get("/logout")

    assert response.status_code == 405


def test_sql_injection_login_blocked(client):
    create_test_user(client)

    response = login(
        client,
        "' OR 1=1 --",
        "TestPassword123!"
    )

    assert b"Invalid username or password." in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_session_cookie_security(client):
    create_test_user(client)

    token = get_csrf_token(client, "/login")

    response = client.post(
        "/login",
        data={
            "username": "authstudent",
            "password": "TestPassword123!",
            "csrf_token": token
        }
    )

    cookie = response.headers.get("Set-Cookie", "")

    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie