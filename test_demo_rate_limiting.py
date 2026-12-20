from test_registration import client, register
from test_rate_limiting import get_login_token, failed_login


def test_attack_rate_limiting_off(client, monkeypatch):

    from app import app

    monkeypatch.setitem(
        app.config,
        "LOGIN_RATE_LIMIT_ENABLED",
        False
    )

    register(
        client,
        "ratestudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    token = get_login_token(client)

    print("\nRATE LIMITING OFF")

    for attempt in range(1, 7):

        response = failed_login(client, token)

        print(f"Attempt {attempt}: HTTP {response.status_code}")

        assert response.status_code == 302

    print("RESULT: All six login attempts were allowed.")


def test_attack_rate_limiting_on(client, monkeypatch):

    from app import app

    monkeypatch.setitem(
        app.config,
        "LOGIN_RATE_LIMIT_ENABLED",
        True
    )

    register(
        client,
        "ratestudent",
        "TestPassword123!",
        "TestPassword123!"
    )

    token = get_login_token(client)

    print("\nRATE LIMITING ON")

    for attempt in range(1, 7):

        response = failed_login(client, token)

        print(f"Attempt {attempt}: HTTP {response.status_code}")

        if attempt <= 5:
            assert response.status_code == 302
        else:
            assert response.status_code == 429

    print("RESULT: Sixth login attempt blocked.")