from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt


class BookingCreate(BaseModel):
    tickets: StrictInt = Field(ge=1)


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    event_id: int
    event_starts_at: datetime
    tickets: int
    unit_price: Decimal
    total_price: Decimal
    booked_at: datetime
    status: Literal["confirmed", "cancelled"]
    cancelled_at: datetime | None
