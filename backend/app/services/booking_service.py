from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import exists, select, update
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingNotFound(Exception): pass
class EventUnavailable(Exception): pass
class InvalidBookingState(Exception): pass
class BookingForbidden(Exception): pass


class BookingService:
    def __init__(self, db: Session):
        self.db = db
        self.bookings = BookingRepository(db)
        self.events = EventRepository(db)

    def create(self, user_id: int, event_id: int, tickets: int) -> Booking:
        if type(tickets) is not int or tickets < 1:
            raise InvalidBookingState
        now = datetime.now(timezone.utc)
        # A single conditional SQL UPDATE makes seat reservation atomic. Disable
        # Python-side session evaluation: SQLite drops timezone info on DateTime reads.
        result = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.starts_at > now, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount != 1:
            self.db.rollback()
            raise EventUnavailable
        event = self.events.get(event_id)
        self.db.refresh(event)  # Refresh an object already present in the identity map.
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            unit_price=event.ticket_price,
            total_price=(event.ticket_price * tickets).quantize(Decimal("0.01")),
            booked_at=now,
            status="confirmed",
        )
        self.bookings.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def list_for_user(self, user_id: int) -> list[Booking]:
        return self.bookings.for_user(user_id)

    def cancel(self, booking_id: int, user_id: int) -> Booking:
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise BookingNotFound
        if booking.user_id != user_id:
            raise BookingForbidden
        now = datetime.now(timezone.utc)
        event = self.events.get(booking.event_id)
        if event is None:
            raise BookingNotFound
        future_event = exists(select(Event.id).where(Event.id == Booking.event_id, Event.starts_at > now))
        result = self.db.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.user_id == user_id,
                   Booking.status == "confirmed", future_event)
            .values(status="cancelled", cancelled_at=now)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount != 1:
            self.db.rollback()
            raise InvalidBookingState
        self.db.execute(
            update(Event).where(Event.id == event.id).values(
                seats_available=Event.seats_available + booking.tickets
            ).execution_options(synchronize_session=False)
        )
        self.db.commit()
        self.db.refresh(event)
        self.db.refresh(booking)
        return booking
