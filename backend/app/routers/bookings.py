
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import (
    Booking,
    BookingStatus,
    Event,
    User,
)
from app.schemas.booking import BookingCreate, BookingResponse

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def is_event_in_future(event_datetime: datetime) -> bool:
    """Handle both timezone-aware and naive MySQL datetimes."""
    if event_datetime.tzinfo is None:
        event_datetime = event_datetime.replace(tzinfo=timezone.utc)

    return event_datetime > datetime.now(timezone.utc)


@router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_booking(
    request: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        # Lock the event row so concurrent bookings cannot oversell seats.
        event = (
            db.query(Event)
            .filter(Event.id == request.event_id)
            .with_for_update()
            .first()
        )

        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        if not is_event_in_future(event.event_datetime):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot book tickets for an event that has already started",
            )

        if event.seats_available < request.tickets:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Not enough tickets available",
            )

        total_price = event.ticket_price * request.tickets

        booking = Booking(
            user_id=current_user.id,
            event_id=event.id,
            tickets=request.tickets,
            total_price=total_price,
            status=BookingStatus.CONFIRMED,
        )

        event.seats_available -= request.tickets

        db.add(booking)
        db.commit()
        db.refresh(booking)

        return booking

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


@router.get("/me", response_model=list[BookingResponse])
@router.get("/my", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.booking_datetime.desc())
        .all()
    )


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        # First locate the booking. Never expose another user's booking.
        booking = (
            db.query(Booking)
            .filter(
                Booking.id == booking_id,
                Booking.user_id == current_user.id,
            )
            .first()
        )

        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )

        # Lock the event row. Booking and cancellation operations for this
        # event are serialized by the same row lock.
        event = (
            db.query(Event)
            .filter(Event.id == booking.event_id)
            .with_for_update()
            .first()
        )

        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        # Re-read and lock the booking after acquiring the event lock.
        booking = (
            db.query(Booking)
            .filter(
                Booking.id == booking_id,
                Booking.user_id == current_user.id,
            )
            .with_for_update()
            .first()
        )

        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )

        if booking.status == BookingStatus.CANCELLED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Booking is already cancelled",
            )

        if not is_event_in_future(event.event_datetime):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel tickets after the event has started",
            )

        booking.status = BookingStatus.CANCELLED
        event.seats_available += booking.tickets

        db.commit()
        db.refresh(booking)

        return booking

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise
