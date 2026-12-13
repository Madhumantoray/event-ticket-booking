# Event Ticket Booking System

A full-stack event discovery and ticket booking application.

## Stack
- API: FastAPI, SQLAlchemy 2, Alembic, PostgreSQL
- UI: React 18, Vite, Tailwind CSS, React Router
- Authentication: JWT access tokens and bcrypt
- Tests: pytest / pytest-cov, Vitest, React Testing Library

## Run locally
1. Copy `.env.example` to `.env` and set a strong JWT secret and administrator password.
2. Start PostgreSQL: `docker compose up -d db`.
3. Start the API:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   alembic upgrade head
   uvicorn app.main:app --reload
   ```
4. Provision the first administrator in another backend terminal:
   ```bash
   ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='at-least-12-characters' python -m app.cli
   ```
5. Start the UI:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

API docs: http://localhost:8000/docs. UI: http://localhost:5173. Vite proxies `/api` requests to the local FastAPI server.

## Main API
All paths are prefixed by `/api`.

| Method | Path | Access |
|---|---|---|
| POST | `/auth/register` | Public |
| POST | `/auth/login` | Public |
| GET | `/events` | Authenticated |
| GET | `/events/search` | Authenticated |
| GET | `/events/{event_id}` | Authenticated |
| POST | `/events` | Admin |
| PUT | `/events/{event_id}` | Admin |
| DELETE | `/events/{event_id}` | Admin |
| POST | `/events/{event_id}/add-seats` | Admin |
| POST | `/bookings/{event_id}/book` | Authenticated |
| GET | `/bookings/me` | Authenticated |
| POST | `/bookings/{booking_id}/cancel` | Booking owner |

Event search accepts `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, and `max_price`. Search returns upcoming events only; date filters use inclusive UTC calendar dates.

## Concurrency and integrity
Ticket inventory is reserved using a single conditional SQL update that checks event time and available seats while decrementing inventory. The booking row is inserted in the same database transaction. A failed insert or commit rolls back the inventory change. Cancellation conditionally changes only a confirmed booking owned by the caller and only before the event starts; the status transition and seat restoration share a transaction. This prevents overselling and duplicate seat restoration.

The unique event-code constraint is the final defense against concurrent duplicate creates/updates. Foreign keys retain booking history. Booking rows snapshot unit price and total at purchase time.

## Tests
```bash
cd backend
pytest --cov=app --cov-report=term-missing
```
CI runs backend tests against PostgreSQL 16, including multi-connection concurrency tests. Local SQLite tests provide fast feedback; concurrency tests are skipped on SQLite.

```bash
cd frontend
npm test
npm run build
```

See [backend/README_TESTING.md](backend/README_TESTING.md) for Red-Green-Refactor guidance and race-condition analysis.

## AI usage
AI assistance was used for design discussion, implementation support, test ideas and documentation. Actual AI conversation exports should be saved unedited in `prompts/`; reconstructed notes must not be presented as original transcripts. The developer should add their own reflection on AI usage.
