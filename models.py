from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from sqlalchemy import String,ForeignKey
from db import Base

class users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="passenger")


class routes(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(primary_key=True)
    origin: Mapped[str] = mapped_column(String(50), nullable=False)
    destination: Mapped[str] = mapped_column(String(50), nullable=False)
    distance_km: Mapped[int] = mapped_column(nullable=False)

class trips(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("routes.id"), nullable=False)
    operator: Mapped[str] = mapped_column(String(50), nullable=False)
    departure_at: Mapped[str] = mapped_column(String(19), nullable=False)
    bus_type: Mapped[str] = mapped_column(String(20), nullable=False)
    fare_inr: Mapped[int] = mapped_column(nullable=False)
    total_seats: Mapped[int] = mapped_column(nullable=False)

class bookings(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id"), nullable=False)
    passenger_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    seats: Mapped[int] = mapped_column(nullable=False)
    amount_inr: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="held")
    created_at: Mapped[str] = mapped_column(String(19), nullable=False)

class ledger(Base):
    __tablename__ = "ledger"

    id: Mapped[int] = mapped_column(primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), nullable=False)
    entry_type: Mapped[str] = mapped_column(String(10), nullable=False)
    amount_inr: Mapped[int] = mapped_column(nullable=False)

