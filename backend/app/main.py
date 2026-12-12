
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.auth import router as auth_router
from app.routers.events import router as events_router
from app.routers.bookings import router as bookings_router

app = FastAPI(
    title="Event Ticket Booking System",
    description="REST API for managing events and ticket bookings",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Event Ticket Booking API is running",
    }


# Existing routes (backward compatibility)
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)

# Assessment-required API routes
app.include_router(auth_router, prefix="/api")
app.include_router(events_router, prefix="/api")
app.include_router(bookings_router, prefix="/api")
