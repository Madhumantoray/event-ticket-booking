# Event Ticket Booking System

A full-stack event ticket booking application for the Incubyte TDD assessment.

## Stack
- Backend: Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL
- Frontend: React, Vite, Tailwind CSS, React Router
- Tests: pytest / pytest-cov, Vitest, React Testing Library
- Authentication: JWT access tokens and bcrypt password hashing

## Backend setup
1. Copy `.env.example` to `.env` and replace the development JWT secret and administrator credentials.
2. Start PostgreSQL: `docker compose up -d db`.
3. Install and start the API:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   alembic upgrade head
   uvicorn app.main:app --reload
   ```
4. In another backend terminal, provision the first administrator:
   ```bash
   ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='use-a-long-secret' python -m app.cli
   ```
   On Windows PowerShell, set `$env:ADMIN_EMAIL` and `$env:ADMIN_PASSWORD` before running `python -m app.cli`.

## Frontend setup
```bash
cd frontend
npm install
npm run dev
```

API docs: http://localhost:8000/docs; frontend: http://localhost:5173.

## Implemented API
All routes are prefixed with `/api`.

| Method | Route | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Register a regular user |
| POST | `/auth/login` | Public | Obtain JWT |
| GET | `/events` | Authenticated | List upcoming events |
| GET | `/events/search` | Authenticated | Filter by name, venue, category, date range and price range |
| GET | `/events/{event_id}` | Authenticated | Retrieve an event |
| POST | `/events` | Admin | Create an event |
| PUT | `/events/{event_id}` | Admin | Update event details |
| DELETE | `/events/{event_id}` | Admin | Delete an event without bookings |
| POST | `/events/{event_id}/add-seats` | Admin | Increase available inventory |
| POST | `/bookings/{event_id}/book` | Authenticated | Book tickets |
| GET | `/bookings/me` | Authenticated | List the caller's bookings |
| POST | `/bookings/{booking_id}/cancel` | Booking owner | Cancel before event start |

Search parameters: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`. Date bounds are inclusive calendar dates in UTC. Search returns upcoming events only.

## Booking guarantees
- Ticket quantities are strict positive integers; booleans, strings and fractional quantities are rejected.
- A conditional SQL `UPDATE` reserves seats only when the event is upcoming and enough seats remain. This prevents overselling under concurrent requests.
- Booking records preserve the unit-price snapshot and total at purchase time.
- Cancellation uses a conditional state transition from `confirmed` to `cancelled`; only the owner can cancel, and the event must not have started. Only the successful transition restores inventory, so retries cannot restore seats twice.
- Events with confirmed bookings cannot be deleted. Foreign keys preserve booking history.

## Tests
```bash
cd backend
pytest --cov=app --cov-report=term-missing
```
```bash
cd frontend
npm test
npm run build
```

## Architecture
Backend dependency direction: API routes -> services -> repositories -> SQLAlchemy models. Routes handle HTTP concerns; services enforce business rules; repositories isolate persistence. PostgreSQL is the runtime database and Alembic owns schema migrations.

## AI usage
AI assistance is used for design discussion, implementation support, test ideas and documentation. Store original, unedited exports of actual AI conversations in `prompts/`; do not represent reconstructed summaries as original transcripts. The developer should write their own reflection on AI usage.
