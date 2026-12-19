# TicketGuard

## University IT Support System

TicketGuard is a secure web-based university IT support system that allows students to create accounts, submit IT support tickets, and manage their own support requests.

The project was developed for the DevOps and Secure Software Development university modules. It demonstrates secure application development, automated testing, collaborative version control, continuous integration, containerization, and Kubernetes deployment.

## Team Members

| Team Member | GitHub Username | Responsibilities |
|---|---|---|
| Raz | RazGovand | Database, registration, authentication, secure error handling, and documentation |
| Karez | karezB | Ticket management, dashboard, access control, and security testing |
| Muhammad | mmiqdad2004-jpg | Automated testing, GitHub Actions, Docker, and Kubernetes |

## Application Features

- Secure student registration
- User login and logout
- Personal student dashboard
- IT support ticket submission
- Personal ticket history
- Individual ticket details
- Ticket ownership verification
- Encrypted ticket descriptions
- Server-side input validation
- Secure error pages and security logging

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| Flask | Web application framework |
| Jinja2 | HTML template rendering |
| HTML and CSS | User interface |
| SQLite | Database storage |
| Werkzeug | Password hashing |
| Flask-WTF | CSRF protection |
| Cryptography | Fernet encryption |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| Git and GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration |
| Docker | Containerization |
| Kubernetes | Container orchestration |

## Project Structure

```text
TicketGuard/
├── .github/
│   └── workflows/
│       └── ci.yml
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── storage.yaml
├── static/
│   ├── dashboard.css
│   └── style.css
├── templates/
│   ├── base.html
│   ├── create_ticket.html
│   ├── dashboard.html
│   ├── error.html
│   ├── index.html
│   ├── login.html
│   ├── my_tickets.html
│   ├── register.html
│   └── view_ticket.html
├── .dockerignore
├── .env.example
├── .gitignore
├── app.py
├── database.py
├── Dockerfile
├── README.md
├── requirements.txt
├── test_authentication.py
├── test_error_handling.py
├── test_registration.py
├── test_tickets.py
└── tickets.py
```

## Application Routes

| Route | Method | Purpose |
|---|---|---|
| / | GET | Homepage |
| /register | GET, POST | Student registration |
| /login | GET, POST | User authentication |
| /dashboard | GET | Personal dashboard |
| /tickets/create | GET, POST | Submit a support ticket |
| /tickets | GET | View personal tickets |
| /tickets/<ticket_id> | GET | View an individual ticket |
| /logout | POST | Secure logout |

## Local Installation

### 1. Clone the Repository

```bash
git clone https://github.com/RazGovand/TicketGuard.git
cd TicketGuard
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows Command Prompt:

```cmd
venv\Scripts\activate.bat
```

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a file named `.env` in the project root using `.env.example` as a reference.

Generate a secure session key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Generate a Fernet encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Add the generated values to `.env`:

```env
SECRET_KEY=your_generated_session_key
ENCRYPTION_KEY=your_generated_fernet_key
```

Replace the placeholder values with the generated keys.

Never commit the actual `.env` file to GitHub.

Keep the encryption key unchanged when using an existing database, otherwise previously encrypted ticket descriptions cannot be decrypted.

### 5. Initialize the Database

```bash
python database.py
```

### 6. Run the Application

```bash
python app.py
```

Open the following address in a web browser:

```text
http://127.0.0.1:5000
```

The application runs locally with Flask debug mode disabled.

## Example Test Accounts

Register the following fictional accounts using the registration page.

| Username | Password |
|---|---|
| studentA | TestPassword123! |
| studentB | TestPassword456! |

These accounts are examples and are not automatically created.

Only fictional data should be used in the application.

## Security Mechanisms

### Password Hashing

Passwords are hashed using Werkzeug's password hashing functionality before being stored in SQLite.

Plaintext passwords are not stored in the database.

### Secure Authentication and Sessions

- Password verification during login
- Generic authentication error messages
- Session clearing during login and logout
- HTTP-only session cookies
- SameSite=Lax cookie configuration
- Thirty-minute permanent session lifetime
- Authentication checks for protected routes

The Secure cookie flag is disabled for local HTTP development. HTTPS and Secure cookies are required for production deployment.

### Server-Side Input Validation

Usernames, passwords, ticket titles, and ticket descriptions are validated on the server.

Allowlist validation restricts accepted characters and input lengths where applicable.

### SQL Injection Prevention

Database queries use parameterized SQL statements to separate user input from SQL commands.

### CSRF Protection

Flask-WTF provides CSRF protection for POST requests.

HTML forms include CSRF tokens, and requests with missing or invalid tokens are rejected.

### Ticket Ownership Verification

Authenticated users can only access tickets associated with their own user ID.

Unauthorized access to another user's ticket returns HTTP 404.

### Data Encryption

Ticket descriptions are encrypted using Fernet before database storage.

Descriptions are decrypted only after the application verifies ticket ownership.

### Secret Management

Session and encryption keys are loaded from environment variables.

Actual secrets are excluded from Git version control and Docker images.

### Secure Error Handling

The application uses a shared error page to avoid exposing internal implementation details.

Flask debug mode is disabled.

### Safe Security Logging

Authentication events and rejected requests are logged without intentionally recording passwords, session tokens, or sensitive ticket descriptions.

## Automated Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The standard test suite contains 42 tests.

| Test File | Number of Tests |
|---|---:|
| test_registration.py | 9 |
| test_authentication.py | 12 |
| test_tickets.py | 14 |
| test_error_handling.py | 7 |
| Total | 42 |

The tests cover registration, password hashing, authentication, session handling, CSRF protection, ticket validation, encryption, access control, and secure error handling.

Temporary databases are used during testing to avoid modifying the application's normal database.

## Security OFF vs ON Demonstrations

Three security mechanisms are demonstrated using isolated pytest tests:

| Mechanism | Expected OFF Result | Expected ON Result |
|---|---|---|
| CSRF protection | Request without token creates a ticket | HTTP 400 and no ticket created |
| Ticket ownership verification | Another user's private ticket is disclosed | HTTP 404 and no disclosure |
| Server-side validation | Invalid ticket is stored | Invalid ticket is rejected |

The demonstration files are supplied separately with the Secure Software Development submission:

- test_demo_csrf.py
- test_demo_idor.py
- test_demo_validation.py

To reproduce the demonstrations, temporarily copy these three files into the project root.

Run:

```bash
python -m pytest test_demo_csrf.py test_demo_idor.py test_demo_validation.py -v -s
```

The demonstration suite contains six tests.

To run the standard and demonstration tests together:

```bash
python -m pytest -v
```

The combined suite contains 48 tests.

The demonstrations temporarily bypass specific security controls inside isolated tests. They must not be used to disable security in a running deployment.

Remove the three demonstration files from the project root after completing the demonstrations.

## Threat Modelling

The security assessment uses the STRIDE methodology:

- Spoofing
- Tampering
- Repudiation
- Information Disclosure
- Denial of Service
- Elevation of Privilege

Threats are assessed using likelihood and impact scores.

The Data Flow Diagram, trust boundaries, threat model, security controls, and demonstration evidence are included in the separate Secure Software Development documentation.

## GitHub Collaboration

The project uses a feature-branch workflow.

Team members develop features on separate branches, submit pull requests, review changes, and merge approved changes into the main branch.

The main branch protection rules require:

- Pull requests before merging
- At least one approving review
- Successful automated status checks
- Up-to-date branches before merging
- Resolution of review conversations
- Protection against force pushes and deletion

## GitHub Actions

The continuous integration workflow is located at:

```text
.github/workflows/ci.yml
```

The workflow runs on push and pull request events.

It performs the following operations:

1. Checks out the repository.
2. Configures Python.
3. Installs project dependencies.
4. Verifies the repository secret configuration.
5. Demonstrates secret masking.
6. Runs the automated pytest suite.

The GitHub repository uses a secret named `SECRET_KEY`.

Actual secret values must not be exposed in workflow logs.

## Docker Deployment

Ensure Docker Desktop is running and a valid `.env` file exists.

The `.env` file must contain unquoted key-value pairs for the following Docker commands.

### Build the Docker Image

```bash
docker build -t myapp:v1 .
```

### Verify the Image

```bash
docker images
```

### Check Image Contents

```bash
docker run --rm --entrypoint ls myapp:v1 -a /app
```

The actual `.env` file, Git metadata, virtual environment, and local database must not be included in the image.

### Run the Container

```bash
docker run -d --name ticketguard -p 127.0.0.1:5000:5000 --env-file .env myapp:v1
```

Open:

```text
http://127.0.0.1:5000
```

### Check Container Status

```bash
docker ps
docker logs ticketguard
```

### Stop the Container

```bash
docker stop ticketguard
```

### Remove the Container

```bash
docker rm ticketguard
```

Removing the standalone container also removes its internal database unless persistent storage is configured.

The Docker image runs the application as a non-root user.

## Kubernetes Deployment

The Kubernetes configuration is designed for a local, single-node academic environment.

The cluster must have access to the locally built `myapp:v1` image and a suitable default storage class.

### 1. Verify Kubernetes

```bash
kubectl get nodes
kubectl get storageclass
```

### 2. Build the Application Image

```bash
docker build -t myapp:v1 .
```

### 3. Create the Kubernetes Secret

```bash
kubectl create secret generic ticketguard-secrets --from-env-file=.env
```

Do not commit actual Kubernetes secret values to GitHub.

### 4. Deploy Persistent Storage

```bash
kubectl apply -f k8s/storage.yaml
```

### 5. Deploy the Application

```bash
kubectl apply -f k8s/deployment.yaml
```

### 6. Create the Service

```bash
kubectl apply -f k8s/service.yaml
```

### 7. Verify Deployment

```bash
kubectl rollout status deployment/ticketguard
kubectl get deployments
kubectl get pods
kubectl get services
kubectl get pvc
```

The deployment is configured with two application replicas.

Both replicas use persistent SQLite storage in the supported local single-node environment.

### 8. Access the Application

Stop any local Flask server or Docker container using port 5000 before starting port forwarding.

```bash
kubectl port-forward service/ticketguard-service 5000:5000 --address 127.0.0.1
```

Open:

```text
http://127.0.0.1:5000
```

### 9. Demonstrate Automatic Pod Recovery

List the application pods:

```bash
kubectl get pods -l app=ticketguard
```

Delete one pod using its actual name:

```bash
kubectl delete pod POD_NAME
```

Observe the replacement:

```bash
kubectl get pods -l app=ticketguard -w
```

Press Ctrl+C to stop watching.

Kubernetes automatically creates a replacement pod to maintain the configured replica count.

Verify that previously stored fictional application data remains available after recovery.

Restart port forwarding if the connection is interrupted.

## Known Limitations

TicketGuard is an academic prototype and is not intended for public production deployment.

Current limitations include:

- Local HTTP instead of HTTPS.
- No dedicated rate limiting.
- No multi-factor authentication.
- Limited security audit logging.
- SQLite concurrency and scalability limitations.
- Kubernetes storage configuration designed for a local single-node cluster.
- No external production-grade secret management service.
- No automated encryption key rotation.
- Flask development server rather than a production WSGI server.

Future improvements could include HTTPS, rate limiting, stronger audit logging, PostgreSQL, production-grade secret management, and a production WSGI server.

## Security Notice

Only fictional student information should be used.

Never upload:

- Actual .env files
- Real session or encryption keys
- Real student information
- Local database files
- Virtual environment folders

## Project Repository

https://github.com/RazGovand/TicketGuard

## Academic Purpose

This project was developed for university coursework in DevOps and Secure Software Development.

TicketGuard demonstrates secure software engineering practices, collaborative development, automated testing, continuous integration, containerization, and Kubernetes orchestration.