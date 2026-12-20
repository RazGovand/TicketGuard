import re

from test_registration import client, register


def get_login_token(client):

    response = client.get("/login")

    assert response.status_code == 200

    return re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    ).group(1)


def failed_login(client, token):

    return client.post(
        "/login",
        data={
            "username": "ratestudent",
            "password": "WrongPassword123!",
            "csrf_token": token
        },
        follow_redirects=False
    )


def test_rate_limiting_enabled_by_default(client):

    from app import app

    assert app.config["LOGIN_RATE_LIMIT_ENABLED"] is True


def test_sixth_login_attempt_blocked(client):

    register(
        client,
        "ratestudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    token = get_login_token(client)

    for attempt in range(5):

        response = failed_login(client, token)

        assert response.status_code == 302

    response = failed_login(client, token)

    assert response.status_code == 429


def test_rate_limit_safe_error_page(client):

    token = get_login_token(client)

    for attempt in range(5):

        failed_login(client, token)

    response = failed_login(client, token)

    assert response.status_code == 429

    assert b"Too Many Requests" in response.data

    assert b"Too many login attempts" in response.data


def test_login_page_get_requests_not_limited(client):

    for attempt in range(10):

        response = client.get("/login")

        assert response.status_code == 200