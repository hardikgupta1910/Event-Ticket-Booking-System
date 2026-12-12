
from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0)

class EventCreate(BaseModel):
    event_code: str = Field(min_length=3, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    venue: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=50)
    event_datetime: datetime
    ticket_price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    seats_available: int = Field(ge=0)

    @field_validator("event_datetime")
    @classmethod
    def event_must_be_in_future(cls, value: datetime):
        now = datetime.now(value.tzinfo)

        if value <= now:
            raise ValueError("Event date and time must be in the future")

        return value


class EventUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    venue: str | None = Field(default=None, min_length=2, max_length=150)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    event_datetime: datetime | None = None
    ticket_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("event_datetime")
    @classmethod
    def event_must_be_in_future(cls, value):
        if value is not None:
            now = datetime.now(value.tzinfo)

            if value <= now:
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
