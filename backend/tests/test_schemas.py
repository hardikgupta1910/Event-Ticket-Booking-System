
import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from pydantic import ValidationError

from app.schemas.user import UserRegister, UserLogin
from app.schemas.event import EventCreate
from app.schemas.booking import BookingCreate


def test_valid_user_registration():
    user = UserRegister(
        username="hardik",
        email="hardik@example.com",
        password="password123"
    )

    assert user.username == "hardik"
    assert user.email == "hardik@example.com"


def test_user_registration_rejects_short_password():
    with pytest.raises(ValidationError):
        UserRegister(
            username="hardik",
            email="hardik@example.com",
            password="123"
        )


def test_user_registration_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserRegister(
            username="hardik",
            email="invalid-email",
            password="password123"
        )


def test_valid_user_login():
    user = UserLogin(
        email="hardik@example.com",
        password="password123"
    )

    assert user.email == "hardik@example.com"


def test_valid_event_creation():
    event = EventCreate(
        event_code="EVT001",
        name="Music Concert",
        venue="Indore Stadium",
        category="Music",
        event_datetime=datetime.now() + timedelta(days=10),
        ticket_price=Decimal("499.00"),
        seats_available=100
    )

    assert event.ticket_price == Decimal("499.00")
    assert event.seats_available == 100


def test_event_rejects_negative_ticket_price():
    with pytest.raises(ValidationError):
        EventCreate(
            event_code="EVT002",
            name="Music Concert",
            venue="Indore Stadium",
            category="Music",
            event_datetime=datetime.now() + timedelta(days=10),
            ticket_price=Decimal("-100.00"),
            seats_available=100
        )


def test_event_rejects_past_date():
    with pytest.raises(ValidationError):
        EventCreate(
            event_code="EVT003",
            name="Old Concert",
            venue="Indore Stadium",
            category="Music",
            event_datetime=datetime.now() - timedelta(days=1),
            ticket_price=Decimal("499.00"),
            seats_available=100
        )


def test_valid_booking_creation():
    booking = BookingCreate(
        event_id=1,
        tickets=3
    )

    assert booking.event_id == 1
    assert booking.tickets == 3


def test_booking_rejects_zero_tickets():
    with pytest.raises(ValidationError):
        BookingCreate(
            event_id=1,
            tickets=0
        )


def test_booking_rejects_invalid_event_id():
    with pytest.raises(ValidationError):
        BookingCreate(
            event_id=0,
            tickets=2
        )
