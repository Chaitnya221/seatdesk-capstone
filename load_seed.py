from fastapi import FastAPI
import bcrypt
from fastapi import Depends
from sqlalchemy.orm import Session
from db import Base, engine, get_db,SessionLocal
from models import bookings, ledger, routes, trips, users
import seed_data

app = FastAPI()
@app.post("/try")
def load(db: Session = Depends(get_db)):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    data = seed_data.build()
    hashed_pw = bcrypt.hashpw(
        data["demo_password"].encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    for u in data["users"]:
        db.add(
            users(
                id=u["id"],
                email=u["email"].strip(),
                full_name=u["full_name"].strip(),
                role=u["role"],
                password_hash=hashed_pw,
            )
        )
    db.commit()

    for r in data["routes"]:
        db.add(
            routes(
                id=r["id"],
                origin=r["origin"],
                destination=r["destination"],
                distance_km=r["distance_km"],
            )
        )
    db.commit()

    for t in data["trips"]:
        db.add(
            trips(
                id=t["id"],
                route_id=t["route_id"],
                operator=t["operator"],
                departure_at=t["departure_at"].strip(),
                bus_type=t["bus_type"],
                fare_inr=t["fare_inr"],
                total_seats=t["total_seats"],
            )
        )
    db.commit()

    for b in data["bookings"]:
        db.add(
            bookings(
                id=b["id"],
                trip_id=b["trip_id"],
                passenger_id=b["passenger_id"],
                seats=b["seats"],
                amount_inr=b["amount_inr"],
                status=b["status"],
                created_at=b["created_at"],
            )
        )
    db.commit()

    for item in data["ledger"]:
        db.add(
            ledger(
                booking_id=item["booking_id"],
                entry_type=item["entry_type"],
                amount_inr=item["amount_inr"],
            )
        )
    db.commit()

    counts = {
        "users": len(data["users"]),
        "routes": len(data["routes"]),
        "trips": len(data["trips"]),
        "bookings": len(data["bookings"]),
        "ledger": len(data["ledger"]),
    }
    print (counts)
    return counts

if __name__ == "__main__":
    with SessionLocal() as db:
        load(db)

