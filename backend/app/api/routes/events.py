from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import Category, EventCreate, EventRead, EventUpdate
from app.services.event_service import DuplicateEventCode, EventHasBookings, EventNotFound, EventService

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/search", response_model=list[EventRead])
def search_events(name: str | None = None, venue: str | None = None, category: Category | None = None, date_from: date | None = None, date_to: date | None = None, min_price: Annotated[Decimal | None, Query(ge=0)] = None, max_price: Annotated[Decimal | None, Query(ge=0)] = None, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=422, detail="date_from must not be after date_to")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="min_price must not exceed max_price")
    return EventService(db).search(name, venue, category, date_from, date_to, min_price, max_price)


@router.get("", response_model=list[EventRead])
def list_events(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return EventService(db).list_upcoming()


@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: int, db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    try:
        return EventService(db).get(event_id)
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")


@router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    try:
        return EventService(db).create(payload)
    except DuplicateEventCode:
        raise HTTPException(status_code=409, detail="An event with this code already exists")


@router.put("/{event_id}", response_model=EventRead)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    try:
        return EventService(db).update(event_id, payload)
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")
    except DuplicateEventCode:
        raise HTTPException(status_code=409, detail="An event with this code already exists")


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    try:
        EventService(db).delete(event_id)
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")
    except EventHasBookings:
        raise HTTPException(status_code=409, detail="Cannot delete an event with bookings or preserved booking history")


@router.post("/{event_id}/add-seats", response_model=EventRead)
def add_event_seats(event_id: int, seats: Annotated[int, Query(ge=1)], db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    db.execute(update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + seats).execution_options(synchronize_session=False))
    db.commit()
    db.refresh(event)
    return event
