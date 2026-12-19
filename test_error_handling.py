import logging
from unittest.mock import patch

from test_registration import client
from test_authentication import login


# Test 1: Custom 404 error page
def test_custom_404_page(client):

    response = client.get("/invalid-page")

    assert response.status_code == 404
    assert b"Page Not Found" in response.data
    assert b"TicketGuard" in response.data


# Test 2: Custom 400 error page
def test_custom_400_page(client):

    response = client.post(
        "/login",
        data={
            "username": "teststudent",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 400
    assert b"Bad Request" in response.data


# Test 3: Custom 405 error page
def test_custom_405_page(client):

    response = client.get("/logout")

    assert response.status_code == 405
    assert b"Method Not Allowed" in response.data
    assert "POST" in response.headers.get("Allow", "")


# Test 4: Secure internal server error page
def test_custom_500_page(client):

    from app import app

    with patch.dict(
        app.view_functions,
        {
            "home": lambda: raise_test_error()
        }
    ):

        response = client.get("/")

    assert response.status_code == 500
    assert b"Internal Server Error" in response.data
    assert b"Sensitive internal test information" not in response.data
    assert b"Traceback" not in response.data


def raise_test_error():

    raise RuntimeError(
        "Sensitive internal test information"
    )


# Test 5: Debug mode disabled
def test_debug_mode_disabled(client):

    from app import app

    assert app.debug is False


# Test 6: Safe HTTP error logging
def test_safe_http_error_logging(client, caplog, monkeypatch):

    from app import security_logger

    monkeypatch.setattr(
        security_logger,
        "propagate",
        True
    )

    with caplog.at_level(
        logging.WARNING,
        logger="ticketguard.security"
    ):

        response = client.get(
            "/invalid-page?token=PrivateTestToken123"
        )

    assert response.status_code == 404

    assert "HTTP request rejected" in caplog.text
    assert "status=404" in caplog.text
    assert "PrivateTestToken123" not in caplog.text


# Test 7: Safe failed authentication logging
def test_safe_authentication_logging(client, caplog, monkeypatch):

    from app import security_logger

    monkeypatch.setattr(
        security_logger,
        "propagate",
        True
    )

    with caplog.at_level(
        logging.WARNING,
        logger="ticketguard.security"
    ):

        login(
            client,
            "unknownstudent",
            "WrongPassword123!"
        )

    assert "Authentication failed" in caplog.text
    assert "unknownstudent" not in caplog.text
    assert "WrongPassword123!" not in caplog.text