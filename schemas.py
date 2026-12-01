from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class UserRegister(BaseModel):
    email: str
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TripItem(BaseModel):
    id: int
    origin: str
    destination: str
    operator: str
    departure_at: str
    bus_type: str
    fare_inr: int
    seats_left: int


class TripPage(BaseModel):
    items: list[TripItem]
    total: int
    page: int
    limit: int


class BookingCreate(BaseModel):
    trip_id: int
    seats: int = Field(ge=1, le=6)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    trip_id: int
    passenger_id: int
    seats: int
    amount_inr: int
    status: str
    created_at: str


class BookingPage(BaseModel):
    items: list[BookingOut]
    total: int
    page: int
    limit: int


class BookingStatusUpdate(BaseModel):
    status: Literal["boarded", "completed"]


class OperatorSummary(BaseModel):
    revenue_inr: int
    bookings_by_status: dict[str, int]
    busiest_route: str | None
    busiest_route_seats: int


class AISearchRequest(BaseModel):
    query: str

class TripQuery(BaseModel):
    origin: str | None = None
    destination: str | None = None
    max_fare_inr: int | None = None
    bus_type: str | None = None    

    