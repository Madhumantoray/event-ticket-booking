from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.event import EventCreate


def event_payload(**overrides):
    payload = {
        "code": "EVT-001",
        "name": "Test Concert",
        "venue": "Main Hall",
        "category": "concert",
        "starts_at": datetime(2030, 1, 1, tzinfo=timezone.utc),
        "ticket_price": Decimal("25.00"),
        "seats_available": 50,
    }
    return payload | overrides


def test_event_schema_accepts_valid_event():
    event = EventCreate(**event_payload())
    assert event.code == "EVT-001"
    assert event.seats_available == 50


@pytest.mark.parametrize("category", ["festival", "other", ""])
def test_event_schema_rejects_unknown_categories(category):
    with pytest.raises(ValidationError):
        EventCreate(**event_payload(category=category))


def test_event_schema_requires_timezone_aware_start():
    with pytest.raises(ValidationError):
        EventCreate(**event_payload(starts_at=datetime(2030, 1, 1)))
