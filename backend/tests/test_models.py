
from app.models import User, Event, Booking
from app.models import UserRole, BookingStatus


def test_user_model_tablename():
    assert User.__tablename__ == "users"


def test_event_model_tablename():
    assert Event.__tablename__ == "events"


def test_booking_model_tablename():
    assert Booking.__tablename__ == "bookings"


def test_default_user_role():
    assert UserRole.USER.value == "user"


def test_booking_status_values():
    assert BookingStatus.CONFIRMED.value == "confirmed"
    assert BookingStatus.CANCELLED.value == "cancelled"
