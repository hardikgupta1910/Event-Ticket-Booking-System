
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.models import Event, Booking, BookingStatus


# --------------------------------------------------
# AUTHENTICATION TESTS
# --------------------------------------------------

def test_user_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "StrongPassword123",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newuser@example.com"
    assert "hashed_password" not in response.json()


def test_duplicate_email_registration(client):
    payload = {
        "username": "newuser",
        "email": "duplicate@example.com",
        "password": "StrongPassword123",
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_public_registration_cannot_create_admin(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "attacker",
            "email": "attacker@example.com",
            "password": "StrongPassword123",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_login_with_invalid_password(client, normal_user):
    response = client.post(
        "/auth/login",
        json={
            "email": normal_user.email,
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401


def test_login_with_nonexistent_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "missing@example.com",
            "password": "StrongPassword123",
        },
    )

    assert response.status_code == 401


def test_get_current_user_profile(client, user_headers, normal_user):
    response = client.get("/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["id"] == normal_user.id
    assert response.json()["email"] == normal_user.email
    assert "hashed_password" not in response.json()


def test_profile_rejects_missing_token(client):
    response = client.get("/auth/me")

    assert response.status_code in (401, 403)


# --------------------------------------------------
# EVENT MANAGEMENT TESTS
# --------------------------------------------------

def test_admin_can_create_event(client, admin_headers):
    event_payload = {
        "event_code": "ADMIN-EVENT-001",
        "name": "Admin Created Event",
        "venue": "Test Stadium",
        "category": "Technology",
        "event_datetime": (
            datetime.now(timezone.utc) + timedelta(days=20)
        ).isoformat(),
        "ticket_price": "599.00",
        "seats_available": 150,
    }

    response = client.post(
        "/events/",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "ADMIN-EVENT-001"


def test_normal_user_cannot_create_event(client, user_headers):
    response = client.post(
        "/events/",
        json={
            "event_code": "USER-EVENT-001",
            "name": "Unauthorized Event",
            "venue": "Test Venue",
            "category": "Technology",
            "event_datetime": (
                datetime.now(timezone.utc) + timedelta(days=20)
            ).isoformat(),
            "ticket_price": "499.00",
            "seats_available": 100,
        },
        headers=user_headers,
    )

    assert response.status_code == 403


def test_event_list_is_public(client, sample_event):
    response = client.get("/events/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == sample_event.event_code


def test_list_events_excludes_past_events(client, db_session, sample_event):
    from datetime import datetime, timedelta, timezone

    past_event = Event(
        event_code="PAST-EVENT-001",
        name="Past Event",
        venue="Old Venue",
        category="Technology",
        event_datetime=datetime.now(timezone.utc) - timedelta(days=1),
        ticket_price=Decimal("200.00"),
        seats_available=50,
    )

    db_session.add(past_event)
    db_session.commit()

    response = client.get("/events/")

    assert response.status_code == 200

    event_ids = [event["id"] for event in response.json()]

    assert sample_event.id in event_ids
    assert past_event.id not in event_ids


def test_list_events_returns_only_future_events(client, db_session):
    from datetime import datetime, timedelta, timezone

    past_event = Event(
        event_code="PAST-EVENT-002",
        name="Past Event Two",
        venue="Old Venue",
        category="Technology",
        event_datetime=datetime.now(timezone.utc) - timedelta(days=2),
        ticket_price=Decimal("200.00"),
        seats_available=50,
    )

    future_event = Event(
        event_code="FUTURE-EVENT-002",
        name="Future Event",
        venue="New Venue",
        category="Technology",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=2),
        ticket_price=Decimal("300.00"),
        seats_available=50,
    )

    db_session.add_all([past_event, future_event])
    db_session.commit()

    response = client.get("/events/")

    assert response.status_code == 200

    event_names = [event["name"] for event in response.json()]

    assert "Future Event" in event_names
    assert "Past Event Two" not in event_names




def test_events_can_be_searched_by_name(client, sample_event):
    response = client.get(
        "/events/",
        params={"search": sample_event.name[:4]},
    )

    assert response.status_code == 200
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )


def test_events_can_be_filtered_by_category(client, sample_event):
    response = client.get(
        "/events/",
        params={"category": sample_event.category},
    )

    assert response.status_code == 200
    assert all(
        event["category"].lower() == sample_event.category.lower()
        for event in response.json()
    )
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )


def test_events_search_and_category_can_be_combined(
    client,
    sample_event,
):
    response = client.get(
        "/events/",
        params={
            "search": sample_event.name[:4],
            "category": sample_event.category,
        },
    )

    assert response.status_code == 200
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )




def test_event_search_by_date_range(client, sample_event):
    event_date = sample_event.event_datetime

    start_date = event_date - timedelta(days=1)
    end_date = event_date + timedelta(days=1)

    response = client.get(
        "/events/search",
        params={
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        },
    )

    assert response.status_code == 200
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )


def test_event_search_by_price_range(client, sample_event):
    response = client.get(
        "/events/search",
        params={
            "min_price": "400",
            "max_price": "600",
        },
    )

    assert response.status_code == 200
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )



def test_event_search_combines_all_filters(client, sample_event):
    event_date = sample_event.event_datetime

    response = client.get(
        "/events/search",
        params={
            "name": sample_event.name[:4],
            "venue": sample_event.venue[:4],
            "category": sample_event.category,
            "start_date": (
                event_date - timedelta(days=1)
            ).isoformat(),
            "end_date": (
                event_date + timedelta(days=1)
            ).isoformat(),
            "min_price": "400",
            "max_price": "600",
        },
    )

    assert response.status_code == 200
    assert any(
        event["id"] == sample_event.id
        for event in response.json()
    )



def test_get_event_by_id(client, sample_event):
    response = client.get(f"/events/{sample_event.id}")

    assert response.status_code == 200
    assert response.json()["id"] == sample_event.id


def test_nonexistent_event_returns_404(client):
    response = client.get("/events/999999")

    assert response.status_code == 404


def test_duplicate_event_code_is_rejected(
    client,
    admin_headers,
    sample_event,
):
    response = client.post(
        "/events/",
        json={
            "event_code": sample_event.event_code,
            "name": "Duplicate Event",
            "venue": "Test Venue",
            "category": "Technology",
            "event_datetime": (
                datetime.now(timezone.utc) + timedelta(days=20)
            ).isoformat(),
            "ticket_price": "499.00",
            "seats_available": 100,
        },
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_admin_can_update_event(
    client,
    admin_headers,
    sample_event,
):
    response = client.patch(
        f"/events/{sample_event.id}",
        json={"name": "Updated Event Name"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Event Name"


def test_event_capacity_cannot_drop_below_booked_tickets(
    client,
    admin_headers,
    user_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 5,
        },
        headers=user_headers,
    )

    assert booking_response.status_code == 201

    response = client.patch(
        f"/events/{sample_event.id}",
        json={"seats_available": 2},
        headers=admin_headers,
    )

    assert response.status_code == 409



###############


def test_admin_can_add_event_seats(
    client,
    admin_headers,
    sample_event,
):
    response = client.post(
        f"/events/{sample_event.id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 150


def test_normal_user_cannot_add_event_seats(
    client,
    user_headers,
    sample_event,
):
    response = client.post(
        f"/events/{sample_event.id}/add-seats",
        json={"seats": 50},
        headers=user_headers,
    )

    assert response.status_code == 403


def test_add_seats_rejects_zero_seats(
    client,
    admin_headers,
    sample_event,
):
    response = client.post(
        f"/events/{sample_event.id}/add-seats",
        json={"seats": 0},
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_add_seats_rejects_nonexistent_event(
    client,
    admin_headers,
):
    response = client.post(
        "/events/999999/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 404


# --------------------------------------------------
# BOOKING TESTS
# --------------------------------------------------

def test_user_can_book_tickets(
    client,
    user_headers,
    sample_event,
):
    response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 3,
        },
        headers=user_headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_id"] == sample_event.id
    assert data["tickets"] == 3
    assert Decimal(str(data["total_price"])) == Decimal("1497.00")
    assert data["status"] == "confirmed"


def test_booking_reduces_available_seats(
    client,
    db_session,
    user_headers,
    sample_event,
):
    client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 3,
        },
        headers=user_headers,
    )
    db_session.rollback()
    db_session.refresh(sample_event)

    assert sample_event.seats_available == 97


def test_booking_rejects_insufficient_seats(
    client,
    user_headers,
    sample_event,
):
    response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 101,
        },
        headers=user_headers,
    )

    assert response.status_code == 409


def test_booking_rejects_nonexistent_event(client, user_headers):
    response = client.post(
        "/bookings/",
        json={
            "event_id": 999999,
            "tickets": 2,
        },
        headers=user_headers,
    )

    assert response.status_code == 404


def test_booking_requires_authentication(client, sample_event):
    response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
    )

    assert response.status_code in (401, 403)


def test_user_can_view_own_booking_history(
    client,
    user_headers,
    sample_event,
):
    client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
        headers=user_headers,
    )

    response = client.get(
        "/bookings/my",
        headers=user_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tickets"] == 2


# --------------------------------------------------
# CANCELLATION TESTS
# --------------------------------------------------

def test_user_can_cancel_own_booking(
    client,
    user_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 3,
        },
        headers=user_headers,
    )

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_cancellation_restores_available_seats(
    client,
    db_session,
    user_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 4,
        },
        headers=user_headers,
    )

    booking_id = booking_response.json()["id"]

    client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    db_session.refresh(sample_event)

    assert sample_event.seats_available == 100



def test_user_cannot_cancel_another_users_booking(
    client,
    user_headers,
    admin_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
        headers=admin_headers,
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 404


def test_cancelled_booking_does_not_restore_seats_twice(
    client,
    admin_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 3,
        },
        headers=admin_headers,
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    first_response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=admin_headers,
    )

    assert first_response.status_code == 200

    second_response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=admin_headers,
    )

    assert second_response.status_code == 409


def test_booking_rejects_zero_tickets(
    client,
    user_headers,
    sample_event,
):
    response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 0,
        },
        headers=user_headers,
    )

    assert response.status_code == 422




def test_booking_cannot_be_cancelled_twice(
    client,
    user_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
        headers=user_headers,
    )

    booking_id = booking_response.json()["id"]

    first_response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    second_response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_user_cannot_cancel_another_users_booking(
    client,
    db_session,
    user_headers,
    sample_event,
):
    # Create a second user.
    from app.models import User, UserRole
    from app.utils.security import hash_password

    another_user = User(
        username="anotheruser",
        email="anotheruser@example.com",
        hashed_password=hash_password("AnotherPassword123"),
        role=UserRole.USER,
    )

    db_session.add(another_user)
    db_session.commit()
    db_session.refresh(another_user)

    # Create booking as the first user.
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
        headers=user_headers,
    )

    booking_id = booking_response.json()["id"]

    # Authenticate as the second user.
    login_response = client.post(
        "/auth/login",
        json={
            "email": "anotheruser@example.com",
            "password": "AnotherPassword123",
        },
    )

    another_token = login_response.json()["access_token"]

    response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {another_token}"},
    )

    assert response.status_code == 404


def test_cannot_book_past_event(
    client,
    db_session,
    user_headers,
    sample_event,
):
    sample_event.event_datetime = (
        datetime.now(timezone.utc) - timedelta(days=1)
    )

    db_session.commit()

    response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 1,
        },
        headers=user_headers,
    )

    assert response.status_code == 400


def test_cannot_cancel_booking_after_event_starts(
    client,
    db_session,
    user_headers,
    sample_event,
):
    booking_response = client.post(
        "/bookings/",
        json={
            "event_id": sample_event.id,
            "tickets": 2,
        },
        headers=user_headers,
    )

    booking_id = booking_response.json()["id"]

    sample_event.event_datetime = (
        datetime.now(timezone.utc) - timedelta(days=1)
    )

    db_session.commit()

    response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    assert response.status_code == 400


# --------------------------------------------------
# CONCURRENT BOOKING TEST
# --------------------------------------------------




def test_concurrent_bookings_do_not_oversell(
    client,
    db_session,
    user_headers,
):
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime, timedelta, timezone
    from decimal import Decimal

    from fastapi.testclient import TestClient
    from app.main import app
    from app.models import Event, Booking, BookingStatus

    event = Event(
        event_code="CONCURRENT-EVENT",
        name="Concurrent Booking Test",
        venue="Test Venue",
        category="Technology",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("100.00"),
        seats_available=5,
    )

    db_session.add(event)
    db_session.commit()
    event_id = event.id

    def make_booking():
        with TestClient(app) as separate_client:
            return separate_client.post(
                "/bookings/",
                json={"event_id": event_id, "tickets": 4},
                headers=user_headers,
            )

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(make_booking),
            executor.submit(make_booking),
        ]
        responses = [future.result() for future in futures]

    # Print API responses BEFORE assertions.
    for response in responses:
        print("STATUS:", response.status_code)
        print("BODY:", response.json())

   
    db_session.rollback()
    db_session.expire_all()

    event = db_session.query(Event).filter(
        Event.id == event_id
    ).one()

    bookings = db_session.query(Booking).filter(
        Booking.event_id == event_id
    ).all()

    print("SEATS AVAILABLE:", event.seats_available)
    print("BOOKINGS FOUND:", len(bookings))

    for booking in bookings:
        print(
            "BOOKING:",
            booking.id,
            booking.tickets,
            booking.status,
            booking.total_price,
        )

    status_codes = sorted(r.status_code for r in responses)
    assert status_codes == [201, 409]

    confirmed_bookings = [
        b for b in bookings if b.status == BookingStatus.CONFIRMED
    ]

    total_booked = sum(b.tickets for b in confirmed_bookings)

    assert event.seats_available == 1
    assert total_booked == 4
    assert total_booked + event.seats_available == 5
