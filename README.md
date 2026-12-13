# Event Ticket Booking System

A full-stack event discovery and ticket booking application. Users can register, sign in, search upcoming events, reserve tickets and manage their own bookings. Administrators can create and maintain events and add seat inventory.

> **Project status:** The repository includes a React client, FastAPI REST API, PostgreSQL configuration, Alembic migrations, automated backend/frontend tests and GitHub Actions CI.

## Contents

- [Features](#features)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Run locally](#run-locally)
- [Database and administrator setup](#database-and-administrator-setup)
- [API reference](#api-reference)
- [Frontend and API integration](#frontend-and-api-integration)
- [Concurrency and data integrity](#concurrency-and-data-integrity)
- [Testing](#testing)
- [Automated test report](docs/TEST_REPORT.md)
- [Screenshots](#screenshots)
- [My AI Usage](#my-ai-usage)
- [Known design decisions](#known-design-decisions)

## Features

### User
- Register and log in using email and password.
- Browse upcoming events and search by event name, venue, category, date range and ticket-price range.
- Book a positive whole-number quantity of tickets, subject to available inventory.
- View personal booking history and cancel eligible bookings.
- See clear loading, empty, success and error states.

### Administrator
- Create, update and delete events.
- Add seats to an existing event.
- Access administration screens only with an administrator account.
- Event deletion is rejected when booking history exists, preserving the audit trail.

### Platform
- JWT bearer authentication and bcrypt password hashing.
- PostgreSQL-backed persistence with SQLAlchemy 2 and Alembic migrations.
- Atomic inventory updates to prevent overselling.
- Backend tests, frontend tests and CI build checks.

## Technology stack

| Area | Technology |
|---|---|
| Backend API | Python, FastAPI, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy 2 |
| Schema migrations | Alembic |
| Authentication | JWT access tokens, bcrypt |
| Frontend | React 18, Vite, React Router |
| Styling | Tailwind CSS |
| Backend tests | pytest, pytest-cov, FastAPI TestClient |
| Frontend tests | Vitest, React Testing Library, jsdom |
| CI | GitHub Actions |
| Local database | Docker Compose, PostgreSQL 16 |

## Architecture

The backend uses a layered structure. HTTP concerns stay in routers; business rules stay in services; persistence is handled through SQLAlchemy and repository/service boundaries.

```text
React SPA (Vite)
  ├── AuthContext / ProtectedRoute (admin role check)
  ├── Pages and reusable components
  └── Shared API client (Bearer JWT)
           │  /api/*
           ▼
FastAPI routers
  ├── Authentication
  ├── Events and search
  └── Bookings
           │
           ▼
Services (business rules and transactions)
           │
           ▼
SQLAlchemy models / database session
           │
           ▼
PostgreSQL
```

The frontend does not connect directly to PostgreSQL. It communicates with the backend over JSON REST endpoints. During local development, Vite proxies `/api` requests to `http://localhost:8000`.

## Repository layout

```text
.
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── api/                 # Dependencies and route handlers
│   │   ├── core/                # Settings, security and errors
│   │   ├── db/                  # SQLAlchemy session/base
│   │   ├── models/              # User, Event and Booking
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Business logic
│   │   └── cli.py               # Administrator provisioning
│   ├── tests/                   # Unit, API and PostgreSQL integration tests
│   └── README_TESTING.md        # TDD and concurrency notes
├── frontend/
│   ├── src/
│   │   ├── api.js               # Shared HTTP/JWT client
│   │   ├── auth/                # Auth context
│   │   ├── components/          # Layout, event cards and route guards
│   │   ├── pages/               # Login, register, events, bookings, admin
│   │   └── test/                # Test setup
│   └── vite.config.js
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
└── README.md
```

## Requirements

- Python 3.12 or newer (CI currently uses Python 3.12).
- Node.js 20 or newer and npm.
- Docker Engine / Docker Desktop with Docker Compose.
- Git.

## Configuration

Copy the root environment template:

```bash
cp .env.example .env
```

| Variable | Purpose | Example / default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection URL | `postgresql+psycopg://event_user:event_password@localhost:5432/event_booking` |
| `JWT_SECRET_KEY` | Secret used to sign access tokens | Replace with a long random secret |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime | `60` |
| `ADMIN_EMAIL` | Email used by the admin provisioning CLI | `admin@example.com` |
| `ADMIN_PASSWORD` | Initial admin password; CLI requires at least 12 characters | Set a unique strong password |

The frontend has a separate optional variable. Copy `frontend/.env.example` to `frontend/.env` if needed:

| Variable | Purpose | Default |
|---|---|---|
| `VITE_API_URL` | API base path used by the browser | `/api` |

Only variables prefixed with `VITE_` are exposed to browser code. Never put database credentials, JWT signing secrets or administrator passwords in frontend environment files.

## Run locally

### 1. Start PostgreSQL

From the repository root:

```bash
docker compose up -d db
```

Check that the database container is healthy:

```bash
docker compose ps
```

### 2. Install and start the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies, apply migrations and run the API:

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`. Interactive OpenAPI documentation is at `http://localhost:8000/docs`.

### 3. Provision an administrator

In a second terminal, from the `backend/` directory with the virtual environment activated:

```bash
# macOS / Linux
ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='use-a-strong-password' python -m app.cli

# Windows PowerShell
$env:ADMIN_EMAIL='admin@example.com'
$env:ADMIN_PASSWORD='use-a-strong-password'
python -m app.cli
```

The CLI creates the account or promotes the matching account to administrator. Public registration does not accept a role field, so users cannot self-assign administrator privileges.

### 4. Install and start the frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite development server proxies `/api` requests to the FastAPI server at `http://localhost:8000`.

### 5. First-use walkthrough

1. Sign in with the administrator account provisioned above.
2. Open **Manage events** and create an upcoming event.
3. Log out and register a normal user account.
4. Search for the event and book one or more tickets.
5. Open **My tickets** and verify the booking.
6. Cancel the booking while the event is still in the future; confirm that inventory is restored.
7. Sign in as the administrator again and verify the event inventory.

## API reference

All endpoints are prefixed with `/api`. Protected endpoints require:

```http
Authorization: Bearer <access_token>
```

### Authentication

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Create a regular user account |
| POST | `/auth/login` | Public | Authenticate and receive a JWT |

Register request:

```json
{ "email": "user@example.com", "password": "at-least-8-characters" }
```

Login request uses the same fields. A successful login returns `access_token`, `token_type` and the authenticated `user` object (`id`, `email`, `role`). Registration always creates a regular `user`; it does not accept a role.

### Events

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/events` | User | List upcoming events |
| GET | `/events/search` | User | Search upcoming events |
| GET | `/events/{event_id}` | User | Get one event |
| POST | `/events` | Admin | Create an event |
| PUT | `/events/{event_id}` | Admin | Update event details |
| DELETE | `/events/{event_id}` | Admin | Delete an event with no booking history |
| POST | `/events/{event_id}/add-seats` | Admin | Add available seats using `{"seats": 10}` |

Event creation fields:

```json
{
  "code": "CONCERT-001",
  "name": "Live Music Night",
  "venue": "Main Arena",
  "category": "concert",
  "starts_at": "2027-01-20T18:30:00+05:30",
  "ticket_price": 799.00,
  "seats_available": 250
}
```

Supported categories are `concert`, `conference`, `sports` and `theatre`. The `starts_at` value must include a timezone. Event search accepts optional query parameters `name`, `venue`, `category`, `date_from`, `date_to`, `min_price` and `max_price`. Date bounds are inclusive UTC calendar dates. Search returns upcoming events only.

Updating an event changes descriptive details, category, start time or price. It does not change `seats_available`; inventory is managed through booking, cancellation and the add-seats endpoint.

### Bookings

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/events/{event_id}/book` | User | Book tickets for an event |
| GET | `/bookings/me` | User | List the current user's bookings |
| POST | `/bookings/{booking_id}/cancel` | Booking owner | Cancel an eligible booking |

Booking request:

```json
{ "tickets": 2 }
```

Ticket quantity must be a strict integer of at least one. Numeric strings, fractional values and booleans are rejected. Booking responses include the booking ID, user/event IDs, ticket quantity, unit-price snapshot, total-price snapshot, booking timestamp and status.

### Common HTTP responses

| Status | Meaning |
|---|---|
| 201 | Resource created / booking confirmed |
| 200 | Request succeeded |
| 204 | Event deleted successfully |
| 401 | Missing, invalid or expired authentication |
| 403 | Authenticated user lacks permission / does not own booking |
| 404 | Event or booking not found |
| 409 | Duplicate event code, insufficient seats, event unavailable, or protected booking history |
| 422 | Request validation failed or booking quantity invalid |

## Frontend and API integration

The React client uses one shared API helper in `frontend/src/api.js`. It:
- Adds the JWT as a `Bearer` token to authenticated requests.
- Sends and parses JSON consistently, including FastAPI validation errors.
- Handles `204 No Content` responses.
- Converts network failures into a user-readable error.
- Clears stored credentials and broadcasts an unauthorized event after a `401`, allowing the authentication context to return the UI to the logged-out state.

`AuthContext` owns login, registration, logout and the current user. `ProtectedRoute` prevents unauthenticated access; the admin route also checks the user's role. The backend independently enforces every authorization rule—frontend route guards are a user-experience feature, not a security boundary.

Pages manage request loading, empty, success and error states. The browser stores the access token in local storage for this demo. For a production deployment, evaluate an HTTP-only, Secure, SameSite cookie strategy and add appropriate CSRF protections; local storage increases the impact of a successful cross-site scripting attack.

## Concurrency and data integrity

Ticket inventory is reserved using a single conditional SQL update that checks the event time and available seats while decrementing inventory. The booking row is inserted in the same database transaction. If the update matches no row, the request cannot book; if the insert or transaction fails, the inventory change rolls back.

Cancellation uses a conditional transition from `confirmed` to `cancelled`, scoped to the booking owner and an event that has not started. Only the transaction that changes the booking state restores the seats. Repeated cancellation cannot restore seats twice.

Additional database protections include:
- Unique event codes to backstop concurrent duplicate create/update requests.
- Foreign keys that preserve booking history.
- Unit-price and total-price snapshots, so later event price changes do not alter past bookings.
- Check constraints ensuring positive ticket quantities, matching booking totals and consistent cancellation timestamps.

More detail is available in [backend/README_TESTING.md](backend/README_TESTING.md).

## Testing

### Backend

From the repository root:

```bash
cd backend
pip install -r requirements.txt
pytest --cov=app --cov-report=term-missing
```

The fast local suite uses a temporary SQLite database. PostgreSQL-specific concurrency tests are skipped on SQLite. To run the full integration/concurrency suite against PostgreSQL, set `TEST_DATABASE_URL` to a dedicated test database and ensure migrations are applied.

```bash
# Example, from backend/
export TEST_DATABASE_URL='postgresql+psycopg://event_user:event_password@localhost:5432/event_booking_test'
alembic upgrade head
pytest --cov=app --cov-report=term-missing
```

Never point tests at a database containing data you need to keep.

### Frontend

```bash
cd frontend
npm install
npm test
npm run build
```

### Continuous integration

The GitHub Actions workflow checks out a fresh copy of the repository on pushes and pull requests targeting `main`. It:
1. Starts PostgreSQL 16 for the backend job.
2. Installs Python dependencies and applies Alembic migrations.
3. Runs backend tests with coverage.
4. Installs frontend dependencies, runs Vitest and builds the production bundle.

## Screenshots

See [docs/screenshots/README.md](docs/screenshots/README.md) for the exact capture checklist. Screenshots should be captured from the running application with representative sample data. No fabricated or placeholder screenshots are presented as actual application output. Add real images to `docs/screenshots/` and update this section with Markdown image links when captured.

Recommended evidence:
- `login.png` — login screen.
- `events-dashboard.png` — event listing and search filters.
- `booking.png` — event card and ticket booking flow.
- `my-bookings.png` — a user's booking history.
- `admin-events.png` — administrator event management.

Example once the image exists in the repository:

```markdown
![Event listing and filters](docs/screenshots/events-dashboard.png)
```

## My AI Usage

AI assistance was used as a development aid for architecture discussion, implementation suggestions, test-case ideas, code review/debugging support and README drafting. The project owner remains responsible for reviewing, understanding, testing and accepting the code.

### Commit attribution

Commits in this repository are authored by the project owner. ChatGPT and Claude are acknowledged here as AI tools that assisted with the work, and their conversation records are linked below. They are not represented as GitHub user accounts or given fabricated `Co-authored-by` identities. A Git commit co-author trailer should be used only when the contributor has a real, verifiable GitHub-associated identity and the attribution accurately reflects that contributor's work. Future AI-assisted changes will continue to be disclosed in the project documentation and their relevant commit messages.

For an accurate academic submission:
- ChatGPT conversation: https://chatgpt.com/share/6b1e9c34-8214-83ec-9356-f7f4035fd42b
- Claude conversation: https://claude.ai/share/73d46afc-ebd1-40be-8215-f10095ac86db
- Gemini conversation: add the original shared link or export if Gemini was used and the evaluator requires all AI records.
- Disclose the AI tool(s) actually used and the tasks for which they were used.
- Review every generated or suggested change and be prepared to explain the implementation.
- Keep the actual prompts/outputs only if the assignment requires them and the original records are available. Do not create reconstructed conversations and label them as verbatim transcripts.
- Add a short personal reflection describing what was accepted, changed or rejected and what was learned.
- Follow the institution's rules on permitted AI assistance and disclosure.

Suggested declaration to adapt truthfully:

> Generative AI tools were used for assistance with software architecture discussion, implementation support, test design and documentation. All submitted code was reviewed and tested by the project author, who is responsible for the final implementation and can explain its design and behavior. AI assistance was not represented as independent human work.

Edit this statement to match the tools and contributions actually used in this project and the requirements of the course. If the evaluator requires prompt logs, attach authentic records separately; this repository does not claim to contain a complete verbatim AI conversation archive.

## Known design decisions

- Public registration cannot assign administrator privileges. An administrator is provisioned through the backend CLI using environment variables.
- Event discovery and search return upcoming events only.
- Updating event details does not overwrite seat inventory.
- An event with booking history cannot be deleted; preserving the relationship protects historical booking records.
- PostgreSQL is the primary application database. SQLite is used for fast local test feedback, not as a substitute for PostgreSQL concurrency testing.
- The frontend uses local storage for JWT persistence as a project-level implementation choice; production deployment should consider a hardened cookie-based session design.
