# TicketGuard

## University IT Support System

TicketGuard is a secure web-based university IT support system that allows students to register, log in, submit IT support tickets, and manage their personal support requests.

The project was developed for the DevOps and Secure Software Development university modules. It demonstrates secure application development, automated testing, threat modelling, collaborative version control, continuous integration, containerization, and Kubernetes deployment.

## Team Members

| Team Member | GitHub Username | Responsibilities |
|---|---|---|
| Raz | RazGovand | Database, registration, authentication, secure error handling, security headers, and documentation |
| Karez | karezB | Ticket management, dashboard, access control, login rate limiting, and security testing |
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
- Cross-Site Request Forgery (CSRF) protection
- HTTP security response headers
- Login rate limiting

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
| Flask-Limiter | Login rate limiting |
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
├── test_demo_rate_limiting.py
├── test_demo_security_headers.py
├── test_error_handling.py
├── test_rate_limiting.py
├── test_registration.py
├── test_security_headers.py
├── test_tickets.py
└── tickets.py
```

## Application Routes

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | Homepage |
| `/register` | GET, POST | Student registration |
| `/login` | GET, POST | User authentication |
| `/dashboard` | GET | Personal dashboard |
| `/tickets/create` | GET, POST | Submit a support ticket |
| `/tickets` | GET | View personal tickets |
| `/tickets/<ticket_id>` | GET | View an individual ticket |
| `/logout` | POST | Secure logout |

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

Never commit the actual `.env` file to GitHub. Keep the encryption key unchanged when using an existing database unless encrypted records are safely migrated to the replacement key.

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

These accounts are examples and are not automatically created. Only fictional data should be used in the application.

## Security Mechanisms

### Password Hashing

Passwords are hashed using Werkzeug's password hashing functionality before being stored in SQLite. Plaintext passwords are not stored in the database.

### Secure Authentication and Sessions

The application implements:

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

Invalid input is rejected before database insertion.

### SQL Injection Prevention

Database queries use parameterized SQL statements to separate user input from SQL commands.

### CSRF Protection

Flask-WTF provides Cross-Site Request Forgery protection for POST requests.

HTML forms include CSRF tokens, and requests with missing or invalid tokens are rejected.

### Ticket Ownership Verification

Authenticated users can only access tickets associated with their own user ID.

Unauthorized access to another user's ticket returns HTTP 404, preventing disclosure of private ticket information.

### Data Encryption

Ticket descriptions are encrypted using Fernet before database storage.

Descriptions are decrypted only after the application verifies ticket ownership.

Ticket titles and other non-encrypted metadata remain stored in the database.

### Secret Management

Session and encryption keys are loaded from environment variables.

Actual secrets are excluded from Git version control and Docker images.

Kubernetes secrets are supplied at runtime rather than hardcoded into configuration files.

### Secure Error Handling

The application uses a shared error page to avoid exposing internal implementation details.

Flask debug mode is disabled.

### Safe Security Logging

Authentication events and rejected requests are logged without intentionally recording passwords, session tokens, or sensitive ticket descriptions.

### HTTP Security Headers

TicketGuard implements browser security headers, including:

- Content Security Policy (CSP)
- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff

Content Security Policy restricts approved resource sources and prevents external websites from embedding TicketGuard in unauthorized frames.

These controls help reduce clickjacking and certain browser-based security risks.

Security headers are enabled by default.

### Login Rate Limiting

Flask-Limiter restricts login POST requests to five attempts per minute per IP address.

The sixth request within the configured period receives HTTP 429 (Too Many Requests).

This reduces repeated password guessing and excessive authentication requests.

Login rate limiting is enabled by default.

The current implementation uses in-memory counters, which are not shared between application replicas.

## Automated Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The final repository contains 54 automated tests.

| Test File | Purpose |
|---|---|
| `test_registration.py` | Registration, password hashing, validation, and CSRF |
| `test_authentication.py` | Login, logout, authentication, and session security |
| `test_tickets.py` | Ticket creation, encryption, validation, and ownership verification |
| `test_error_handling.py` | Secure error responses and security logging |
| `test_security_headers.py` | HTTP security response headers |
| `test_rate_limiting.py` | Login rate limiting |
| `test_demo_security_headers.py` | Security headers OFF versus ON demonstrations |
| `test_demo_rate_limiting.py` | Login rate limiting OFF versus ON demonstrations |

### Final Test Results

All 54 automated tests passed locally and through GitHub Actions.

Temporary databases are used during testing to avoid modifying the application's normal database.

## Security OFF vs ON Demonstrations

Security mechanisms were evaluated using isolated demonstrations with protections temporarily disabled and enabled.

| Security Mechanism | Protection OFF | Protection ON |
|---|---|---|
| CSRF protection | Request without a token creates a ticket | HTTP 400 and no ticket created |
| Ticket ownership verification | Another user's private ticket is disclosed | HTTP 404 and no disclosure |
| Server-side validation | Invalid ticket is stored | Invalid ticket is rejected |
| HTTP security headers | External website can embed TicketGuard in an iframe | Browser blocks unauthorized framing |
| Login rate limiting | All six login attempts reach authentication logic | Sixth attempt blocked with HTTP 429 |

The three primary security concepts documented in the Secure Software Development report are:

1. CSRF protection
2. HTTP security headers
3. Login rate limiting

Ticket ownership verification and server-side validation are included as supplementary security demonstrations.

### Security Demonstrations Included in the Repository

Run the security headers demonstration:

```bash
python -m pytest test_demo_security_headers.py -v -s
```

Run the login rate limiting demonstration:

```bash
python -m pytest test_demo_rate_limiting.py -v -s
```

### Additional Security Demonstrations

The following demonstration files are supplied separately with the Secure Software Development submission:

- `test_demo_csrf.py`
- `test_demo_idor.py`
- `test_demo_validation.py`

Temporarily copy these files into the project root to reproduce the additional demonstrations.

```bash
python -m pytest test_demo_csrf.py test_demo_idor.py test_demo_validation.py -v -s
```

These supplementary files contain six demonstration tests, separate from the final repository's 54-test count.

The demonstrations temporarily bypass specific security controls inside isolated tests only.

They must not be used to disable security in a running deployment.

## Threat Modelling

The security assessment uses the STRIDE methodology:

- Spoofing
- Tampering
- Repudiation
- Information Disclosure
- Denial of Service
- Elevation of Privilege

Threats are assessed using likelihood and impact scores.

The identified threats include unauthorized account access, SQL injection, disclosure of sensitive data, unauthorized ticket access, CSRF, invalid input, clickjacking, and repeated password guessing.

The Data Flow Diagram, trust boundaries, STRIDE threat model, risk assessment, security controls, and demonstration evidence are included in the separate Secure Software Development documentation.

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

All three team members contributed at least five non-merge commits.

### Branch Protection Demonstration

A direct push to the protected main branch was rejected.

An intentionally failing pull request was also created to demonstrate failed required CI checks and blocked merging.

The demonstration pull request was closed without merging, preserving the working main branch.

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

The final GitHub Actions workflow successfully executed the 54-test suite.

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

Readiness and liveness probes are configured to monitor application health.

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

### 10. Verify Data Persistence

Create a fictional student account and submit a test ticket.

Verify that previously stored application data remains available after pod replacement.

Database queries were used to confirm matching records across both replicas and after automatic pod replacement.

Restart port forwarding if the connection is interrupted.

### 11. Verify Final Security Configuration

```bash
kubectl exec deployment/ticketguard -- python -c "from app import app; print('Security headers:', app.config['SECURITY_HEADERS_ENABLED']); print('Login rate limiting:', app.config['LOGIN_RATE_LIMIT_ENABLED'])"
```

Expected output:

```text
Security headers: True
Login rate limiting: True
```

Both security mechanisms were verified as enabled in the final Kubernetes deployment.

## Known Limitations

TicketGuard is an academic prototype and is not intended for public production deployment.

Current limitations include:

- Local HTTP instead of HTTPS.
- In-memory login rate limiting, with counters that reset when the application restarts.
- Rate-limit counters are not shared across Kubernetes replicas.
- No multi-factor authentication.
- Limited security audit logging.
- SQLite concurrency and scalability limitations.
- Kubernetes storage configuration designed for a local single-node cluster.
- No external production-grade secret management service.
- No automated encryption key rotation.
- Flask development server rather than a production WSGI server.
- The prototype implements the student-facing workflow without a complete IT staff ticket management portal.

Future improvements could include HTTPS, shared persistent rate-limit storage, stronger audit logging, PostgreSQL, multi-factor authentication, production-grade secret management, and a production WSGI server.

## AI Usage

ChatGPT was used to assist with project planning, code explanations, security control implementation, automated testing, troubleshooting, and documentation.

AI-generated suggestions were reviewed and validated through local testing, GitHub Actions, browser demonstrations, Docker testing, and Kubernetes deployment.

Errors identified during AI-assisted development were corrected and documented in the separate project reports.

## Security Notice

Only fictional student information should be used.

Never upload:

- Actual `.env` files
- Real session or encryption keys
- Real student information
- Local database files
- Virtual environment folders

Security protections must remain enabled during normal application operation.

## Project Repository

https://github.com/RazGovand/TicketGuard

## Academic Purpose

This project was developed for university coursework in DevOps and Secure Software Development.

TicketGuard demonstrates secure software engineering practices, collaborative development, threat modelling, automated testing, continuous integration, containerization, Kubernetes orchestration, and application recovery.