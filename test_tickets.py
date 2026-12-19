import database

from test_registration import client, register
from test_authentication import login, get_csrf_token


PASSWORD = "TestPassword123!"
TITLE = "University email problem"
DESCRIPTION = "I cannot access my university email account."


# Helper: create and authenticate a student
def create_student(client, username="ticketstudent"):

    register(client, username, PASSWORD, PASSWORD)

    login(client, username, PASSWORD)


# Helper: submit a ticket
def submit_ticket(client, title=TITLE, description=DESCRIPTION):

    token = get_csrf_token(client, "/tickets/create")

    return client.post(
        "/tickets/create",
        data={
            "title": title,
            "description": description,
            "csrf_token": token
        },
        follow_redirects=True
    )


# Helper: retrieve the latest ticket
def get_latest_ticket():

    conn = database.get_db_connection()

    try:

        return conn.execute(
            "SELECT * FROM tickets ORDER BY id DESC LIMIT 1"
        ).fetchone()

    finally:

        conn.close()


# Test 1: authenticated ticket creation page
def test_ticket_creation_page(client):

    create_student(client)

    response = client.get("/tickets/create")

    assert response.status_code == 200
    assert b"Submit a ticket" in response.data


# Test 2: successful ticket submission
def test_successful_ticket_submission(client):

    create_student(client)

    response = submit_ticket(client)

    assert response.status_code == 200
    assert b"Ticket submitted successfully!" in response.data

    ticket = get_latest_ticket()

    assert ticket is not None
    assert ticket["title"] == TITLE
    assert ticket["status"] == "Open"


# Test 3: invalid ticket title
def test_invalid_ticket_title(client):

    create_student(client)

    response = submit_ticket(client, title="Hi")

    assert b"Title must contain" in response.data
    assert get_latest_ticket() is None


# Test 4: invalid ticket description
def test_invalid_ticket_description(client):

    create_student(client)

    response = submit_ticket(client, description="Short")

    assert b"Description must contain" in response.data
    assert get_latest_ticket() is None


# Test 5: malicious input rejection
def test_malicious_ticket_input(client):

    create_student(client)

    response = submit_ticket(
        client,
        title="<script>alert(1)</script>"
    )

    assert b"Title must contain" in response.data
    assert get_latest_ticket() is None


# Test 6: encrypted ticket description
def test_ticket_description_encryption(client):

    from app import cipher

    create_student(client)

    submit_ticket(client)

    ticket = get_latest_ticket()

    assert ticket is not None
    assert ticket["description"] != DESCRIPTION
    assert DESCRIPTION not in ticket["description"]

    decrypted = cipher.decrypt(
        ticket["description"].encode("utf-8")
    ).decode("utf-8")

    assert decrypted == DESCRIPTION


# Test 7: personal ticket history
def test_personal_ticket_history(client):

    create_student(client)

    submit_ticket(client)

    response = client.get("/tickets")

    assert response.status_code == 200
    assert TITLE.encode() in response.data


# Test 8: authorized ticket viewing
def test_authorized_ticket_viewing(client):

    create_student(client)

    submit_ticket(client)

    ticket = get_latest_ticket()

    response = client.get(
        f"/tickets/{ticket['id']}"
    )

    assert response.status_code == 200
    assert DESCRIPTION.encode() in response.data


# Test 9: ticket history ownership protection
def test_ticket_history_ownership(client):

    create_student(client, "studentA")

    submit_ticket(client)

    token = get_csrf_token(client, "/dashboard")

    client.post(
        "/logout",
        data={"csrf_token": token}
    )

    create_student(client, "studentB")

    response = client.get("/tickets")

    assert response.status_code == 200
    assert TITLE.encode() not in response.data
    assert b"No tickets yet" in response.data


# Test 10: IDOR protection
def test_unauthorized_ticket_access(client):

    create_student(client, "studentA")

    submit_ticket(client)

    ticket = get_latest_ticket()

    token = get_csrf_token(client, "/dashboard")

    client.post(
        "/logout",
        data={"csrf_token": token}
    )

    create_student(client, "studentB")

    response = client.get(
        f"/tickets/{ticket['id']}"
    )

    assert response.status_code == 404
    assert DESCRIPTION.encode() not in response.data


# Test 11: unauthenticated ticket creation
def test_unauthenticated_ticket_creation(client):

    response = client.get("/tickets/create")

    assert response.status_code == 302
    assert "/login" in response.location


# Test 12: unauthenticated ticket history
def test_unauthenticated_ticket_history(client):

    response = client.get("/tickets")

    assert response.status_code == 302
    assert "/login" in response.location


# Test 13: unauthenticated ticket viewing
def test_unauthenticated_ticket_viewing(client):

    response = client.get("/tickets/1")

    assert response.status_code == 302
    assert "/login" in response.location


# Test 14: ticket submission CSRF protection
def test_ticket_csrf_protection(client):

    create_student(client)

    response = client.post(
        "/tickets/create",
        data={
            "title": TITLE,
            "description": DESCRIPTION
        }
    )

    assert response.status_code == 400
    assert get_latest_ticket() is None