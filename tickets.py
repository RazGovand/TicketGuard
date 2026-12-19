import re

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort
)

from database import get_db_connection


def create_ticket_blueprint(cipher, login_required):

    tickets = Blueprint("tickets", __name__)

    # Secure ticket creation
    @tickets.route("/tickets/create", methods=["GET", "POST"])
    @login_required
    def create_ticket():

        if request.method == "POST":

            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()

            if not re.fullmatch(
                r"[A-Za-z0-9 .,!?()'/_-]{5,100}",
                title
            ):

                flash(
                    "Title must contain 5-100 valid characters.",
                    "error title-error"
                )

                return redirect(
                    url_for("tickets.create_ticket")
                )

            if not re.fullmatch(
                r"[A-Za-z0-9 .,!?()'/_:;@#\r\n-]{10,1000}",
                description
            ):

                flash(
                    "Description must contain 10-1000 valid characters.",
                    "error description-error"
                )

                return redirect(
                    url_for("tickets.create_ticket")
                )

            encrypted_description = cipher.encrypt(
                description.encode("utf-8")
            ).decode("utf-8")

            conn = get_db_connection()

            try:

                conn.execute(
                    """
                    INSERT INTO tickets
                    (user_id, title, description, status)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        session["user_id"],
                        title,
                        encrypted_description,
                        "Open"
                    )
                )

                conn.commit()

            finally:

                conn.close()

            flash(
                "Ticket submitted successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

        return render_template("create_ticket.html")


    # Personal ticket history
    @tickets.route("/tickets")
    @login_required
    def my_tickets():

        conn = get_db_connection()

        try:

            user_tickets = conn.execute(
                """
                SELECT
                    id,
                    title,
                    status,
                    datetime(created_at, '+3 hours') AS created_at
                FROM tickets
                WHERE user_id = ?
                ORDER BY tickets.created_at DESC, id DESC
                """,
                (session["user_id"],)
            ).fetchall()

        finally:

            conn.close()

        return render_template(
            "my_tickets.html",
            tickets=user_tickets
        )


    # Secure individual ticket details
    @tickets.route("/tickets/<int:ticket_id>")
    @login_required
    def view_ticket(ticket_id):

        conn = get_db_connection()

        try:

            ticket = conn.execute(
                """
                SELECT
                    id,
                    title,
                    description,
                    status,
                    datetime(created_at, '+3 hours') AS created_at
                FROM tickets
                WHERE id = ? AND user_id = ?
                """,
                (
                    ticket_id,
                    session["user_id"]
                )
            ).fetchone()

        finally:

            conn.close()

        if ticket is None:

            abort(404)

        decrypted_description = cipher.decrypt(
            ticket["description"].encode("utf-8")
        ).decode("utf-8")

        return render_template(
            "view_ticket.html",
            ticket=ticket,
            description=decrypted_description
        )


    return tickets