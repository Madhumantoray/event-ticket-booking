import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier
import pytest
from sqlalchemy import select, func
from sqlalchemy.orm import sessionmaker
from app.models.event import Event
from app.models.user import User
from app.models.booking import Booking
from app.services.booking_service import BookingService, EventUnavailable

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL","").startswith(("postgresql://","postgresql+psycopg://")),
    reason="Real concurrent transaction tests run against PostgreSQL in CI.",
)

def test_parallel_bookings_never_oversell(db_engine):
    factory = sessionmaker(bind=db_engine, autoflush=False, expire_on_commit=False)
    with factory() as db:
        users = [User(email=f"parallel-{i}@example.com",password_hash="test",role="user") for i in range(12)]
        db.add_all(users)
        event = Event(code="RACE-1",name="Race Test",venue="Arena",category="concert",
            starts_at=datetime.now(timezone.utc)+timedelta(days=10),ticket_price=Decimal("100.00"),seats_available=5)
        db.add(event); db.commit()
        user_ids, event_id = [u.id for u in users], event.id
    barrier = Barrier(len(user_ids))
    def attempt(user_id):
        with factory() as db:
            barrier.wait(timeout=15)
            try:
                BookingService(db).create(user_id,event_id,1)
                return "booked"
            except EventUnavailable:
                return "unavailable"
    with ThreadPoolExecutor(max_workers=len(user_ids)) as pool:
        results = list(pool.map(attempt,user_ids))
    with factory() as db:
        remaining = db.get(Event,event_id).seats_available
        confirmed = db.scalar(select(func.count(Booking.id)).where(Booking.event_id==event_id,Booking.status=="confirmed"))
    assert results.count("booked")==5
    assert results.count("unavailable")==7
    assert remaining==0 and confirmed==5

def test_parallel_cancellation_restores_seats_once(db_engine):
    factory = sessionmaker(bind=db_engine,autoflush=False,expire_on_commit=False)
    with factory() as db:
        user=User(email="cancel-race@example.com",password_hash="test",role="user")
        event=Event(code="RACE-CANCEL",name="Cancel Race",venue="Arena",category="concert",
            starts_at=datetime.now(timezone.utc)+timedelta(days=10),ticket_price=Decimal("100.00"),seats_available=10)
        db.add_all([user,event]); db.commit()
        booking=BookingService(db).create(user.id,event.id,3)
        user_id,event_id,booking_id=user.id,event.id,booking.id
    barrier=Barrier(2)
    def cancel():
        with factory() as db:
            barrier.wait(timeout=10)
            try:
                BookingService(db).cancel(booking_id,user_id); return "cancelled"
            except Exception:
                return "lost-race"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:cancel(),range(2)))
    with factory() as db:
        assert db.get(Event,event_id).seats_available==10
        assert db.get(Booking,booking_id).status=="cancelled"
    assert results.count("cancelled")==1
