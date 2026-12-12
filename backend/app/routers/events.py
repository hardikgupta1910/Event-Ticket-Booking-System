from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime
from app.database import get_db
from app.dependencies import get_current_admin
from app.models import Event, Booking, BookingStatus, User
from app.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    AddSeatsRequest,
)
from pydantic import BaseModel, Field
from app.dependencies import get_current_user
from app.routers.bookings import create_booking
from app.schemas.booking import BookingCreate, BookingResponse

router = APIRouter(prefix="/events", tags=["Events"])


class EventBookingRequest(BaseModel):
    tickets: int = Field(ge=1)


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    request: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    existing_event = (
        db.query(Event).filter(Event.event_code == request.event_code).first()
    )

    if existing_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        )

    event = Event(**request.model_dump())

    db.add(event)

    try:
        db.commit()
        db.refresh(event)
    except Exception:
        db.rollback()
        raise

    return event


@router.get("/", response_model=list[EventResponse])
def list_events(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1),
    category: str | None = Query(default=None, min_length=2),
    db: Session = Depends(get_db),
):
    query = db.query(Event).filter(Event.event_datetime > datetime.now())

    if search:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            Event.name.ilike(search_term) | Event.venue.ilike(search_term)
        )

    if category:
        query = query.filter(Event.category.ilike(category.strip()))

    return query.order_by(Event.event_datetime.asc()).offset(skip).limit(limit).all()


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = Query(default=None, min_length=1),
    venue: str | None = Query(default=None, min_length=1),
    category: str | None = Query(default=None, min_length=1),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date cannot be after end date",
        )

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Minimum price cannot exceed maximum price",
            )

    query = db.query(Event)

    if name:
        query = query.filter(Event.name.ilike(f"%{name.strip()}%"))

    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue.strip()}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category.strip()}%"))

    if start_date:
        query = query.filter(Event.event_datetime >= start_date)

    if end_date:
        query = query.filter(Event.event_datetime <= end_date)

    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.event_datetime.asc()).all()


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    request: EventBookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking_request = BookingCreate(
        event_id=event_id,
        tickets=request.tickets,
    )

    return create_booking(
        request=booking_request,
        db=db,
        current_user=current_user,
    )


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    request: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    result = (
        db.query(Event)
        .filter(Event.id == event_id)
        .update(
            {Event.seats_available: (Event.seats_available + request.seats)},
            synchronize_session=False,
        )
    )

    if result == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    db.commit()

    event = db.query(Event).filter(Event.id == event_id).first()

    return event


@router.patch("/{event_id}", response_model=EventResponse)
@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    request: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    updates = request.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    if "seats_available" in updates:
        confirmed_tickets = (
            db.query(Booking)
            .filter(
                Booking.event_id == event_id,
                Booking.status == BookingStatus.CONFIRMED,
            )
            .all()
        )

        booked_count = sum(booking.tickets for booking in confirmed_tickets)

        if updates["seats_available"] < booked_count:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Available seats cannot be less than confirmed bookings",
            )

    for field, value in updates.items():
        setattr(event, field, value)

    db.commit()
    db.refresh(event)

    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    existing_booking = db.query(Booking).filter(Booking.event_id == event_id).first()

    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Events with booking history cannot be deleted",
        )

    db.delete(event)
    db.commit()
