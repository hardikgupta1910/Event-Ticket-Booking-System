
from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.events import router as events_router
from app.routers.bookings import router as bookings_router

app = FastAPI(
    title="Event Ticket Booking System",
    description="REST API for managing events and ticket bookings",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Event Ticket Booking API is running",
    }


app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
