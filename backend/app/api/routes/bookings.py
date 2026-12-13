from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import BookingRead
from app.services.booking_service import (
    BookingForbidden, BookingNotFound, BookingService, EventUnavailable, InvalidBookingState,
)

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("/me", response_model=list[BookingRead])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BookingService(db).list_for_user(user.id)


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
