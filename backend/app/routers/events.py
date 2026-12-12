
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_admin
from app.models import Event, Booking, BookingStatus, User
from app.schemas.event import EventCreate, EventUpdate, EventResponse

router = APIRouter(prefix="/events", tags=["Events"])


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
        db.query(Event)
        .filter(Event.event_code == request.event_code)
        .first()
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
    query = db.query(Event)

    if search:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            Event.name.ilike(search_term)
            | Event.venue.ilike(search_term)
        )

    if category:
        query = query.filter(
            Event.category.ilike(category.strip())
        )

    return (
        query
        .order_by(Event.event_datetime.asc())
        .offset(skip)
        .limit(limit)
        .all()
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


@router.patch("/{event_id}", response_model=EventResponse)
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

    existing_booking = (
        db.query(Booking)
        .filter(Booking.event_id == event_id)
        .first()
    )

    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Events with booking history cannot be deleted",
        )

    db.delete(event)
    db.commit()
