import logging
import os
import time
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()  # Load .env before local imports

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from sqlalchemy.orm import Session
from advisories import ADVISORIES
from algo import merge_sorted,cosine_similarity
from mock_llm import mock_embed

from db import get_db
from mock_llm import mock_parse_trip_request
from models import bookings, ledger, routes, trips, users
from schemas import (
    AISearchRequest,
    BookingCreate,
    BookingOut,
    BookingPage,
    BookingStatusUpdate,
    OperatorSummary,
    TripItem,
    TripPage,
    TripQuery,
)
from security import require_role, router as auth_router
from seed_data import DESK_NOW

FMT = "%Y-%m-%d %H:%M:%S"

logger = logging.getLogger("seatdesk")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="SeatDesk API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500","http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time"] = f"{duration_ms:.2f}ms"
    logger.info(
        "%s %s : %s (%.2fms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


# --- Helper functions ---

def hours_until(departure_at, now):
    dep_time = datetime.strptime(departure_at, FMT)
    now_time = datetime.strptime(now, FMT)
    return (dep_time - now_time).total_seconds() / 3600


def get_seats_left(db, trip):
    active_bookings = (
        db.query(bookings)
        .filter(bookings.trip_id == trip.id, bookings.status != "cancelled")
        .all()
    )
    booked_seats = 0
    for b in active_bookings:
        booked_seats += b.seats
    return trip.total_seats - booked_seats


def make_trip_dict(db, trip, route):
    return {
        "id": trip.id,
        "origin": route.origin,
        "destination": route.destination,
        "operator": trip.operator,
        "departure_at": trip.departure_at,
        "bus_type": trip.bus_type,
        "fare_inr": trip.fare_inr,
        "seats_left": get_seats_left(db, trip),
    }


def write_notification(booking_id, passenger_id, trip_id, seats):
    with open("notifications.log", "a", encoding="utf-8") as f:
        f.write(
            f"booking {booking_id}: passenger={passenger_id} trip={trip_id} seats={seats}\n"
        )


# --- Health & Trips ---

# Checks whether the API is running.
@app.get("/health")
def health():
    return {"status": "ok"}


# Lists upcoming trips with optional filters and pagination.
@app.get("/trips", response_model=TripPage)
def list_trips(
    origin: str | None = None,
    destination: str | None = None,
    bus_type: str | None = None,
    max_fare: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    all_trips = (
        db.query(trips)
        .filter(trips.departure_at >= DESK_NOW)
        .order_by(trips.id.asc())
        .all()
    )

    matched = []
    for trip in all_trips:
        route = db.query(routes).filter(routes.id == trip.route_id).first()

        if origin and route.origin.lower() != origin.strip().lower():
            continue
        if destination and route.destination.lower() != destination.strip().lower():
            continue
        if bus_type and trip.bus_type.lower() != bus_type.strip().lower():
            continue
        if max_fare is not None and trip.fare_inr > max_fare:
            continue

        matched.append(make_trip_dict(db, trip, route))

    total = len(matched)
    start = (page - 1) * limit
    end = start + limit
    return {"items": matched[start:end], "total": total, "page": page, "limit": limit}


# Gets the details of one trip.
@app.get("/trips/{trip_id}", response_model=TripItem)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(trips).filter(trips.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    route = db.query(routes).filter(routes.id == trip.route_id).first()
    return make_trip_dict(db, trip, route)


# --- Bookings ---

# Creates a held booking for the signed-in passenger.
@app.post("/bookings", response_model=BookingOut, status_code=201)
def create_booking(
    body: BookingCreate,
    background_tasks: BackgroundTasks,
    current_user: users = Depends(require_role("passenger")),
    db: Session = Depends(get_db),
):
    trip = db.query(trips).filter(trips.id == body.trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    if trip.departure_at < DESK_NOW:
        raise HTTPException(status_code=400, detail="Trip has already departed")

    seats_left = get_seats_left(db, trip)
    if body.seats > seats_left:
        raise HTTPException(status_code=400, detail=f"Only {seats_left} seats left")

    new_booking = bookings(
        trip_id=trip.id,
        passenger_id=current_user.id,
        seats=body.seats,
        amount_inr=body.seats * trip.fare_inr,
        status="held",
        created_at=DESK_NOW,
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    background_tasks.add_task(
        write_notification,
        new_booking.id,
        new_booking.passenger_id,
        new_booking.trip_id,
        new_booking.seats,
    )

    return new_booking


# Lists bookings visible to the signed-in user, with optional filtering and pagination.
@app.get("/bookings", response_model=BookingPage)
def list_bookings(
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: users = Depends(require_role("passenger", "operator")),
    db: Session = Depends(get_db),
):
    query = db.query(bookings)
    if current_user.role == "passenger":
        query = query.filter(bookings.passenger_id == current_user.id)
    if status is not None:
        query = query.filter(bookings.status == status)

    all_items = query.order_by(bookings.id.asc()).all()
    total = len(all_items)
    start = (page - 1) * limit
    end = start + limit
    return {"items": all_items[start:end], "total": total, "page": page, "limit": limit}


# Confirms a held booking and records its payment.
@app.post("/bookings/{booking_id}/pay", response_model=BookingOut)
def pay_booking(
    booking_id: int,
    current_user: users = Depends(require_role("passenger")),
    db: Session = Depends(get_db),
):
    booking = db.query(bookings).filter(bookings.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.passenger_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your booking")
    if booking.status != "held":
        raise HTTPException(status_code=400, detail="Only held bookings can be paid")

    booking.status = "confirmed"
    db.add(ledger(booking_id=booking.id, entry_type="charge", amount_inr=booking.amount_inr))
    db.commit()
    db.refresh(booking)
    return booking


# Advances a booking from confirmed to boarded or from boarded to completed.
@app.patch("/bookings/{booking_id}/status", response_model=BookingOut)
def update_booking_status(
    booking_id: int,
    body: BookingStatusUpdate,
    current_user: users = Depends(require_role("operator", "conductor")),
    db: Session = Depends(get_db),
):
    booking = db.query(bookings).filter(bookings.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status == "confirmed" and body.status == "boarded":
        booking.status = "boarded"
    elif booking.status == "boarded" and body.status == "completed":
        booking.status = "completed"
    else:
        raise HTTPException(status_code=400, detail="Invalid status transition")

    db.commit()
    db.refresh(booking)
    return booking


# Cancels an eligible booking and calculates any refund.
@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    current_user: users = Depends(require_role("passenger")),
    db: Session = Depends(get_db),
):
    booking = db.query(bookings).filter(bookings.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.passenger_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your booking")
    if booking.status not in ("held", "confirmed"):
        raise HTTPException(status_code=400, detail="Booking cannot be cancelled")

    was_confirmed = booking.status == "confirmed"
    booking.status = "cancelled"
    refund_inr = 0

    if was_confirmed:
        trip = db.query(trips).filter(trips.id == booking.trip_id).first()
        hours = hours_until(trip.departure_at, DESK_NOW)

        if hours >= 24:
            percent = 90
        elif hours >= 12:
            percent = 50
        else:
            percent = 0

        refund_inr = (booking.amount_inr * percent) // 100
        if refund_inr > 0:
            db.add(ledger(booking_id=booking.id, entry_type="refund", amount_inr=refund_inr))

    db.commit()
    db.refresh(booking)

    return {
        "id": booking.id,
        "status": booking.status,
        "refund_inr": refund_inr,
    }


# --- Operator Desk ---

# Returns operator revenue, booking counts, and the busiest route.
@app.get("/operator/summary", response_model=OperatorSummary)
def operator_summary(
    current_user: users = Depends(require_role("operator")),
    db: Session = Depends(get_db),
):
    # 1. Revenue = total charges minus total refunds
    total_charges = 0
    total_refunds = 0
    for entry in db.query(ledger).all():
        if entry.entry_type == "charge":
            total_charges += entry.amount_inr
        elif entry.entry_type == "refund":
            total_refunds += entry.amount_inr
    revenue_inr = total_charges - total_refunds

    # 2. Count bookings per status and sum non-cancelled seats per route
    all_bookings = db.query(bookings).all()
    bookings_by_status = {}
    seats_per_route = {}

    for b in all_bookings:
        bookings_by_status[b.status] = bookings_by_status.get(b.status, 0) + 1
        if b.status != "cancelled":
            trip = db.query(trips).filter(trips.id == b.trip_id).first()
            seats_per_route[trip.route_id] = seats_per_route.get(trip.route_id, 0) + b.seats

    # 3. Pick route with most non-cancelled seats (tie-break: lowest route_id)
    busiest_route = None
    busiest_route_seats = 0
    for route_id in sorted(seats_per_route.keys()):
        if seats_per_route[route_id] > busiest_route_seats:
            busiest_route_seats = seats_per_route[route_id]
            route = db.query(routes).filter(routes.id == route_id).first()
            busiest_route = f"{route.origin} to {route.destination}"

    return {
        "revenue_inr": revenue_inr,
        "bookings_by_status": bookings_by_status,
        "busiest_route": busiest_route,
        "busiest_route_seats": busiest_route_seats,
    }


# Cancels held bookings that are more than 15 minutes old.
@app.post("/operator/release-stale-holds")
def release_stale_holds(
    current_user: users = Depends(require_role("operator")),
    db: Session = Depends(get_db),
):
    now_dt = datetime.strptime(DESK_NOW, FMT)
    held_bookings = (
        db.query(bookings)
        .filter(bookings.status == "held")
        .order_by(bookings.id.asc())
        .all()
    )

    released_ids = []
    for b in held_bookings:
        created_dt = datetime.strptime(b.created_at, FMT)
        age_minutes = (now_dt - created_dt).total_seconds() / 60
        if age_minutes > 15:
            b.status = "cancelled"
            released_ids.append(b.id)

    db.commit()
    return {"released": len(released_ids), "booking_ids": released_ids}


# --- Assistant ---

# Parses a natural-language trip request and returns up to 5 matching upcoming trips.
@app.post("/ai/search")
def ai_trip_search(payload: AISearchRequest, db: Session = Depends(get_db)):
    raw = mock_parse_trip_request(payload.query)
    try:
        if not raw or not raw.strip():
            raise ValueError("Empty reply")
        parsed = TripQuery.model_validate_json(raw)
    except (ValueError, ValidationError):
        raise HTTPException(status_code=502, detail="Invalid or empty model reply")

    all_trips = (
        db.query(trips)
        .filter(trips.departure_at >= DESK_NOW)
        .order_by(trips.id.asc())
        .all()
    )

    matched = []
    for trip in all_trips:
        route = db.query(routes).filter(routes.id == trip.route_id).first()

        if parsed.origin and route.origin.lower() != parsed.origin.strip().lower():
            continue
        if parsed.destination and route.destination.lower() != parsed.destination.strip().lower():
            continue
        if parsed.bus_type and trip.bus_type.lower() != parsed.bus_type.strip().lower():
            continue
        if parsed.max_fare_inr is not None and trip.fare_inr > parsed.max_fare_inr:
            continue

        matched.append(make_trip_dict(db, trip, route))

    return {
        "parsed": parsed.model_dump(),
        "total": len(matched),
        "trips": matched[:5],
    }

@app.get("/advisories/search")
def search_advisories(
    q: str = Query(..., min_length=3),
    top_k: int = Query(3, ge=1, le=8),
):
    query_vec = mock_embed(q)

    scored = [
        {
            **adv,
            "score": round(cosine_similarity(query_vec, mock_embed(f"{adv['title']} {adv['text']}")), 4),
        }
        for adv in ADVISORIES
    ]

    scored.sort(key=lambda item: (-item["score"], item["id"]))
    return scored[:top_k]


@app.get("/routes/{route_id}/timetable")
def get_combined_timetable(
    route_id: int,
    operator_a: str,
    operator_b: str,
    db: Session = Depends(get_db),
):
    if not db.query(routes).filter(routes.id == route_id).first():
        raise HTTPException(status_code=404, detail="Route not found")

    upcoming = (
        db.query(trips)
        .filter(trips.route_id == route_id, trips.departure_at >= DESK_NOW)
        .order_by(trips.departure_at.asc())
        .all()
    )

    list_a = [t for t in upcoming if t.operator == operator_a]
    list_b = [t for t in upcoming if t.operator == operator_b]
    merged = merge_sorted(list_a, list_b, key=lambda t: t.departure_at)

    return [
        {"trip_id": t.id, "operator": t.operator, "departure_at": t.departure_at}
        for t in merged
    ]