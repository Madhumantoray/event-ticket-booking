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
from app.services.booking_service import BookingService, EventUnavailable, InvalidBookingState
from app.services.auth_service import AuthService, EmailAlreadyRegistered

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
            except InvalidBookingState:
                return "lost-race"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:cancel(),range(2)))
    with factory() as db:
        assert db.get(Event,event_id).seats_available==10
        assert db.get(Booking,booking_id).status=="cancelled"
    assert results.count("cancelled")==1



def test_parallel_duplicate_registrations_create_exactly_one_user(db_engine):
    from threading import Barrier
    from sqlalchemy import func, select
    from app.models.user import User

    factory = sessionmaker(bind=db_engine, autoflush=False, expire_on_commit=False)
    barrier = Barrier(2)

    def register():
        with factory() as db:
            barrier.wait(timeout=10)
            try:
                AuthService(db).register("same-race@example.com", "strong-password-123")
                return "created"
            except EmailAlreadyRegistered:
                return "duplicate"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: register(), range(2)))

    with factory() as db:
        count = db.scalar(select(func.count(User.id)).where(User.email == "same-race@example.com"))
    assert results.count("created") == 1
    assert results.count("duplicate") == 1
    assert count == 1
