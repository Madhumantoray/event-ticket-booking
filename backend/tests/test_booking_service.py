from datetime import datetime, timezone
from decimal import Decimal

import pytest

from app.models.user import User
from app.schemas.event import EventCreate
from app.services.booking_service import BookingService, InvalidBookingState
from app.services.event_service import EventService


def test_booking_and_cancellation_restore_inventory_exactly_once(db_session):
    user = User(email="attendee@example.com", password_hash="not-used", role="user")
    db_session.add(user)
    db_session.commit()
    event = EventService(db_session).create(EventCreate(code="LIVE-1", name="Live Show", venue="Arena", category="concert", starts_at=datetime(2035, 1, 1, tzinfo=timezone.utc), ticket_price=Decimal("250.00"), seats_available=10))
    service = BookingService(db_session)

    booking = service.create(user.id, event.id, 2)
    assert booking.total_price == Decimal("500.00")
    assert EventService(db_session).get(event.id).seats_available == 8

    service.cancel(booking.id, user.id)
    assert EventService(db_session).get(event.id).seats_available == 10
    with pytest.raises(InvalidBookingState):
        service.cancel(booking.id, user.id)
    assert EventService(db_session).get(event.id).seats_available == 10
