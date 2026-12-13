import pytest
from pydantic import ValidationError

from app.schemas.booking import BookingCreate


@pytest.mark.parametrize("quantity", [0, -1, 1.5, "2", True])
def test_booking_quantity_must_be_a_positive_strict_integer(quantity):
    with pytest.raises(ValidationError):
        BookingCreate(tickets=quantity)


def test_booking_quantity_accepts_positive_integer():
    assert BookingCreate(tickets=3).tickets == 3
