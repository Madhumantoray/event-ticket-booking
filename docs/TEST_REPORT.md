# Automated Test Report

**Commit tested:** `b1c2409ebbd684385392a0900f04a73649dbeeeb`  
**CI run:** [GitHub Actions run #49116517020](https://github.com/Madhumantoray/event-ticket-booking/actions/runs/49116517020)  
**Result:** Passed (backend and frontend jobs)

## Backend

- PostgreSQL 16 service container started successfully.
- Python dependencies installed successfully.
- Alembic migrations applied successfully.
- pytest result: **34 passed**.
- Line coverage: **90%** (578 statements, 59 missed).
- PostgreSQL concurrency tests ran in CI, including parallel booking and cancellation behavior and concurrent duplicate registration.

## Frontend

- npm dependencies installed successfully.
- Vitest result: **10 passed across 4 test files**.
- Vite production build completed successfully (43 modules transformed).

## Additional coverage added

- Case-insensitive duplicate registration returns HTTP 409.
- Registration rejects passwords exceeding bcrypt's 72-byte UTF-8 limit.
- Overlong login attempts fail as invalid credentials.
- Booking endpoint contract is `POST /api/events/{event_id}/book`.
- Seat inventory endpoint accepts JSON `{"seats": 5}` and rejects query-only input.
- Non-admin seat inventory updates are rejected.
- Booking cancellation is not offered in the UI after the event start time.
- Admin datetime editing formats ISO timestamps for the browser's local `datetime-local` input.

## Scope and limitations

This report records the automated checks in the linked CI run. It is not a penetration-test report, dependency vulnerability audit, or guarantee that the application has no security defects. Browser screenshots are intentionally not included until captured from a real running application; generated mockups are not presented as product evidence.
