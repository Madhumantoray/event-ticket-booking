from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def add(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.flush()
        return booking

    def for_user(self, user_id: int):
        return list(self.db.scalars(select(Booking).where(Booking.user_id == user_id).order_by(Booking.booked_at.desc())))

    def has_confirmed_for_event(self, event_id: int) -> bool:
        return self.db.scalar(select(Booking.id).where(
            Booking.event_id == event_id, Booking.status == "confirmed"
        ).limit(1)) is not None
