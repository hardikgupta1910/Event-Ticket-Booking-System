
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    Enum as SQLAlchemyEnum,
    CheckConstraint,
    Numeric
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# User roles
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


# Booking status
class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


# User Model
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[UserRole] = mapped_column(
        SQLAlchemyEnum(UserRole),
        default=UserRole.USER,
        nullable=False
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="user"
    )


# Event Model
class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    event_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    venue: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    event_datetime: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    ticket_price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    seats_available: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="event"
    )

    __table_args__ = (
        CheckConstraint(
            "ticket_price >= 0",
            name="ck_event_ticket_price"
        ),
        CheckConstraint(
            "seats_available >= 0",
            name="ck_event_seats_available"
        ),
    )


# Booking Model
class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id"),
        nullable=False
    )

    tickets: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    total_price: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    booking_datetime: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    status: Mapped[BookingStatus] = mapped_column(
        SQLAlchemyEnum(BookingStatus),
        default=BookingStatus.CONFIRMED,
        nullable=False
    )

    user: Mapped["User"] = relationship(
        back_populates="bookings"
    )

    event: Mapped["Event"] = relationship(
        back_populates="bookings"
    )

    __table_args__ = (
        CheckConstraint(
            "tickets >= 1",
            name="ck_booking_tickets"
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_booking_total_price"
        ),
    )
