from datetime import datetime, timezone
from decimal import Decimal

import pytest

from app.schemas.event import EventCreate, EventUpdate
from app.services.event_service import DuplicateEventCode, EventNotFound, EventService


def payload(code="SHOW-1"):
    return EventCreate(code=code, name="Jazz Night", venue="Town Hall", category="concert", starts_at=datetime(2035, 5, 1, 18, tzinfo=timezone.utc), ticket_price=Decimal("499.00"), seats_available=100)


def test_admin_event_service_can_create_retrieve_update_and_delete(db_session):
    service = EventService(db_session)
    created = service.create(payload())
    assert service.get(created.id).name == "Jazz Night"

    updated = service.update(created.id, EventUpdate(name="Jazz Evening", ticket_price=Decimal("599.00")))
    assert updated.name == "Jazz Evening"
    assert updated.seats_available == 100

    service.delete(created.id)
    with pytest.raises(EventNotFound):
        service.get(created.id)


def test_event_code_must_be_unique(db_session):
    service = EventService(db_session)
    service.create(payload())
    with pytest.raises(DuplicateEventCode):
        service.create(payload())


def test_event_search_filters_text_category_and_price(db_session):
    service = EventService(db_session)
    service.create(payload())
    service.create(payload("SHOW-2").model_copy(update={"name": "Tech Summit", "category": "conference", "ticket_price": Decimal("1200.00")}))
    results = service.search(name="jazz", venue="town", category="concert", min_price=Decimal("400"), max_price=Decimal("600"))
    assert [event.code for event in results] == ["SHOW-1"]
