
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventCreate(BaseModel):
    event_code: str = Field(min_length=3, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    venue: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=50)
    event_datetime: datetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    seats_available: int = Field(ge=0)

    @field_validator("event_datetime")
    @classmethod
    def event_must_be_in_future(cls, value: datetime):
        if value <= datetime.now(value.tzinfo):
            raise ValueError("Event date and time must be in the future")
        return value


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    seats_available: int
