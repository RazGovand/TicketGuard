from test_registration import client


def test_security_headers_off(client, monkeypatch):

    from app import app

    monkeypatch.setitem(
        app.config,
        "SECURITY_HEADERS_ENABLED",
        False
    )

    response = client.get("/")

    assert response.status_code == 200

    print("\nSECURITY HEADERS OFF")

    print(
        "Content-Security-Policy:",
        response.headers.get("Content-Security-Policy")
    )

    print(
        "X-Frame-Options:",
        response.headers.get("X-Frame-Options")
    )

    assert "Content-Security-Policy" not in response.headers

    assert "X-Frame-Options" not in response.headers

    print("RESULT: Anti-framing protection absent.")


def test_security_headers_on(client, monkeypatch):

    from app import app

    monkeypatch.setitem(
        app.config,
        "SECURITY_HEADERS_ENABLED",
        True
    )

    response = client.get("/")

    assert response.status_code == 200

    print("\nSECURITY HEADERS ON")

    print(
        "Content-Security-Policy:",
        response.headers.get("Content-Security-Policy")
    )

    print(
        "X-Frame-Options:",
        response.headers.get("X-Frame-Options")
    )

    assert "frame-ancestors 'none'" in (
        response.headers["Content-Security-Policy"]
    )

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers["X-Content-Type-Options"] == "nosniff"

    print("RESULT: Anti-framing protection enabled.")