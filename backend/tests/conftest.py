
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

from app.database import Base, get_db
from app.main import app
from app.models import User, UserRole, Event, Booking
from app.utils.security import hash_password


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is missing from backend/.env")

if not TEST_DATABASE_URL.endswith("/event_booking_test"):
    raise RuntimeError(
        "Tests must use the event_booking_test database."
    )


test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session():
    session = TestingSessionLocal()

    yield session

    session.query(Booking).delete()
    session.query(Event).delete()
    session.query(User).delete()
    session.commit()
    session.close()


@pytest.fixture
def client():
    # IMPORTANT: Create a NEW session for EVERY API request.
    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def normal_user(db_session):
    user = User(
        username="testuser",
        email="testuser@example.com",
        hashed_password=hash_password("TestPassword123"),
        role=UserRole.USER,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


@pytest.fixture
def admin_user(db_session):
    admin = User(
        username="testadmin",
        email="testadmin@example.com",
        hashed_password=hash_password("AdminPassword123"),
        role=UserRole.ADMIN,
    )

    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    return admin


@pytest.fixture
def user_token(client, normal_user):
    response = client.post(
        "/auth/login",
        json={
            "email": normal_user.email,
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]


@pytest.fixture
def admin_token(client, admin_user):
    response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminPassword123",
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]


@pytest.fixture
def user_headers(user_token):
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def sample_event(db_session):
    from datetime import datetime, timedelta, timezone
    from decimal import Decimal

    event = Event(
        event_code="TEST-EVENT-001",
        name="Integration Test Event",
        venue="Test Venue",
        category="Technology",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("499.00"),
        seats_available=100,
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    return event
