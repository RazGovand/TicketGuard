from test_registration import client


def test_content_security_policy(client):

    response = client.get("/")

    assert response.status_code == 200

    policy = response.headers["Content-Security-Policy"]

    assert "default-src 'self'" in policy
    assert "script-src 'self'" in policy
    assert "frame-ancestors 'none'" in policy
    assert "object-src 'none'" in policy
    assert "form-action 'self'" in policy


def test_clickjacking_protection(client):

    response = client.get("/")

    assert response.headers["X-Frame-Options"] == "DENY"


def test_mime_sniffing_protection(client):

    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_security_headers_on_error_page(client):

    response = client.get("/nonexistent-page")

    assert response.status_code == 404

    assert "Content-Security-Policy" in response.headers

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers["X-Content-Type-Options"] == "nosniff"