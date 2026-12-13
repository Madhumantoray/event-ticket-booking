from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingRead
from app.services.booking_service import (
    BookingForbidden, BookingNotFound, BookingService, EventUnavailable, InvalidBookingState,
)

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("/me", response_model=list[BookingRead])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BookingService(db).list_for_user(user.id)


@router.post("/{event_id}/book", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
def book_tickets(
    event_id: int,
    payload: BookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        return BookingService(db).create(user.id, event_id, payload.tickets)
    except EventUnavailable:
        raise HTTPException(status_code=409, detail="Event has started, does not exist, or has insufficient seats")
    except InvalidBookingState:
        raise HTTPException(status_code=422, detail="Ticket quantity must be a positive integer")


@router.post("/{booking_id}/cancel", response_model=BookingRead)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        return BookingService(db).cancel(booking_id, user.id)
    except BookingNotFound:
        raise HTTPException(status_code=404, detail="Booking not found")
    except BookingForbidden:
        raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
    except InvalidBookingState:
        raise HTTPException(status_code=409, detail="Booking is already cancelled or the event has started")
