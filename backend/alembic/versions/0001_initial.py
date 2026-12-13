"""Create users, events and bookings."""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("email", sa.String(255), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("role", sa.String(20), nullable=False, server_default="user"), sa.CheckConstraint("role IN ('user', 'admin')", name="ck_users_role"))
    op.create_index("uq_users_email_lower", "users", [sa.text("lower(email)")], unique=True)
    op.create_table("events", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("code", sa.String(50), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("venue", sa.String(200), nullable=False), sa.Column("category", sa.String(30), nullable=False), sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False), sa.Column("ticket_price", sa.Numeric(10, 2), nullable=False), sa.Column("seats_available", sa.Integer(), nullable=False), sa.CheckConstraint("category IN ('concert', 'conference', 'sports', 'theatre')", name="ck_events_category"), sa.CheckConstraint("ticket_price >= 0", name="ck_events_ticket_price_nonnegative"), sa.CheckConstraint("seats_available >= 0", name="ck_events_seats_nonnegative"))
    op.create_index("ix_events_code", "events", ["code"], unique=True)
    op.create_index("ix_events_name", "events", ["name"])
    op.create_index("ix_events_venue", "events", ["venue"])
    op.create_index("ix_events_category", "events", ["category"])
    op.create_index("ix_events_starts_at", "events", ["starts_at"])
    op.create_table("bookings", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False), sa.Column("event_id", sa.Integer(), sa.ForeignKey("events.id", ondelete="RESTRICT"), nullable=False), sa.Column("tickets", sa.Integer(), nullable=False), sa.Column("unit_price", sa.Numeric(10, 2), nullable=False), sa.Column("total_price", sa.Numeric(12, 2), nullable=False), sa.Column("booked_at", sa.DateTime(timezone=True), nullable=False), sa.Column("status", sa.String(20), nullable=False, server_default="confirmed"), sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True), sa.CheckConstraint("tickets >= 1", name="ck_bookings_tickets_positive"), sa.CheckConstraint("status IN ('confirmed', 'cancelled')", name="ck_bookings_status"))
    op.create_index("ix_bookings_user_id", "bookings", ["user_id"])
    op.create_index("ix_bookings_event_id", "bookings", ["event_id"])


def downgrade() -> None:
    op.drop_table("bookings")
    op.drop_table("events")
    op.drop_index("uq_users_email_lower", table_name="users")
    op.drop_table("users")
