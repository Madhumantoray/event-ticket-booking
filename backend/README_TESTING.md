# Backend TDD and concurrency notes

## Red-Green-Refactor
1. **Red:** add a failing test for one observable rule, such as a regular user receiving HTTP 403 when creating an event.
2. **Green:** implement the smallest production change that makes the test pass.
3. **Refactor:** improve structure without changing behavior, then rerun the suite.

API tests use FastAPI TestClient and SQLAlchemy sessions. CI runs tests against PostgreSQL 16. Local tests use a temporary SQLite file for quick feedback. Parallel transaction tests intentionally skip SQLite because its locking model is not a substitute for PostgreSQL row-level concurrency.

## Race conditions and guarantees

### Booking race
A read-then-write approach (read available seats, subtract in Python, then update) is unsafe: two transactions can read the same inventory. Instead the service executes one conditional update:

```sql
UPDATE events
SET seats_available = seats_available - :tickets
WHERE id = :event_id AND starts_at > :now AND seats_available >= :tickets;
```

PostgreSQL locks the updated event row. A competing transaction waits and re-evaluates the predicate against the committed row. The booking insert and inventory decrement share one transaction; a failure rolls both back.

### Cancellation race
Cancellation changes a booking only while it is confirmed, belongs to the caller, and its event has not started. Only the transaction that changes one row restores seats. The status change and restoration share a transaction.

### Other integrity boundaries
- Pydantic StrictInt rejects booleans, numeric strings and fractional ticket counts.
- Unique database constraints backstop duplicate event-code checks.
- Foreign keys preserve booking history.
- Booking price snapshots preserve the price paid.

Run tests with `cd backend && pytest --cov=app --cov-report=term-missing`. For concurrent tests, set TEST_DATABASE_URL to a PostgreSQL test database.
