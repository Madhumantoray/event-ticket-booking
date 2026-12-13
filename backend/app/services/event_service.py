from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventUpdate


class EventNotFound(Exception): pass
class DuplicateEventCode(Exception): pass
class EventHasBookings(Exception): pass


class EventService:
    def __init__(self, db: Session):
        self.db = db
        self.events = EventRepository(db)
        self.bookings = BookingRepository(db)

    def create(self, data: EventCreate) -> Event:
        if self.events.get_by_code(data.code):
            raise DuplicateEventCode
        event = Event(**data.model_dump())
        try:
            self.events.add(event)
            self.db.commit()
            self.db.refresh(event)
            return event
        except IntegrityError:
            self.db.rollback()
            raise DuplicateEventCode

    def get(self, event_id: int) -> Event:
        event = self.events.get(event_id)
        if event is None:
            raise EventNotFound
        return event

    def list_upcoming(self) -> list[Event]:
        return self.events.list_upcoming(datetime.now(timezone.utc))

    def search(self, name: str | None = None, venue: str | None = None, category: str | None = None, date_from: date | None = None, date_to: date | None = None, min_price: Decimal | None = None, max_price: Decimal | None = None) -> list[Event]:
        stmt = select(Event).where(Event.starts_at > datetime.now(timezone.utc))
        if name:
            stmt = stmt.where(Event.name.ilike(f"%{name.strip()}%"))
        if venue:
            stmt = stmt.where(Event.venue.ilike(f"%{venue.strip()}%"))
        if category:
            stmt = stmt.where(Event.category == category)
        if date_from:
            stmt = stmt.where(Event.starts_at >= datetime.combine(date_from, time.min, tzinfo=timezone.utc))
        if date_to:
            stmt = stmt.where(Event.starts_at < datetime.combine(date_to + timedelta(days=1), time.min, tzinfo=timezone.utc))
        if min_price is not None:
            stmt = stmt.where(Event.ticket_price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Event.ticket_price <= max_price)
        return self.events.search(stmt.order_by(Event.starts_at))

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "code" in changes:
            existing = self.events.get_by_code(changes["code"])
            if existing and existing.id != event_id:
                raise DuplicateEventCode
        # Inventory is changed only through booking, cancellation and add-seats.
        for key, value in changes.items():
            setattr(event, key, value)
        try:
            self.db.commit()
            self.db.refresh(event)
            return event
        except IntegrityError:
            self.db.rollback()
            raise DuplicateEventCode

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)
        if self.bookings.has_confirmed_for_event(event_id):
            raise EventHasBookings
        self.events.delete(event)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise EventHasBookings
