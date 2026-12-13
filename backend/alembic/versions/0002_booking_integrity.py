"""Add booking price and cancellation consistency constraints."""

from alembic import op

revision = "0002_booking_integrity"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_bookings_total_matches",
        "bookings",
        "total_price = unit_price * tickets",
    )
    op.create_check_constraint(
        "ck_bookings_cancelled_at_consistent",
        "bookings",
        "(status = 'confirmed' AND cancelled_at IS NULL) OR "
        "(status = 'cancelled' AND cancelled_at IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint("ck_bookings_cancelled_at_consistent", "bookings", type_="check")
    op.drop_constraint("ck_bookings_total_matches", "bookings", type_="check")
