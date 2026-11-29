# seatdesk-capstone
SeatDesk is a secure intercity bus seat-booking desk with SQLAlchemy inventory, FastAPI role-based REST API, cosine-similarity policy search, and vanilla JS client.

---

# PART A :

## TASK 5

> **R3** - It is supposed to interpret trips with zero bookings which is the reason why we use left join in it. For counting all the bookings we use count and used join to receive a joint output. Group by is used for grouping for aggregate as well as non aggregate values. Having is used to check only the rows where b.id in the join is equals to zero.

* **a)** An inner join between trips and bookings will result in 46 trips and it can be found out by doing `select t.id from trips t join bookings b on t.id = b.trip_id group by t.id`.
* **b)** Replacing the `b.id` in select with `(*)` leads to 4 rows returning 1 instead of zero because each row is counted as its own seperate count as they are grouped by different values.


## Part B: The Secured Booking API

### Checkpoints W01-W28 Log

W01: GET /health -> 200 {"status": "ok"}
W02: POST /auth/login (aarav with wrong password) -> 401
W03: GET /auth/me (aarav) -> 200 {"id": 5, "email": "aarav@mail.test", "full_name": "Aarav Rao", "role": "passenger"} (no password_hash)
W04: GET /auth/me (no token) -> 401
W05: POST /auth/register {"email": "new.user@mail.test", "password": "Password1!", "full_name": "New User"} -> 201 (access_token and token_type returned)
W06: POST /auth/register (same registration again) -> 400
W07: POST /auth/register {"password": "short"} -> 422
W08: GET /trips -> 200 total 40, page 1, limit 10, ids [2, 3, 4, 5, 7, 8, 9, 10, 12, 13]; X-Process-Time present; first item {"id": 2, "origin": "Bengaluru", "destination": "Chennai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Sleeper", "fare_inr": 920, "seats_left": 26}
W09: GET /trips?origin=Pune&destination=Goa -> 200 total 4, ids [42, 43, 44, 45]
W10: GET /trips?max_fare=600 -> 200 total 12, ids [5, 8, 9, 10, 22, 23, 24, 25, 27, 28]
W11: GET /trips?origin=pune&destination=goa&max_fare=800 -> 200 total 2, ids [42, 43]
W12: GET /trips?page=2&limit=15 -> 200 total 40, page 2, limit 15, ids [20, 22, 23, 24, 25, 27, 28, 29, 30, 32, 33, 34, 35, 37, 38]
W13: GET /trips?max_fare=0, then GET /trips?limit=51 -> 422 for both
W14: GET /trips/22, then GET /trips/999 -> 200 (Pune - Mumbai, departure_at 2026-12-01 18:00:00, AC Seater, fare_inr 260, seats_left 35); then 404
W15: GET /operator/summary (aarav) -> 403
W16: GET /operator/summary (ops.manager@seatdesk.test) -> 200 revenue_inr 182705; bookings_by_status confirmed 62, cancelled 18, held 14, completed 16; busiest_route "Goa to Mumbai", busiest_route_seats 38
W17: POST /operator/release-stale-holds (ops.manager), then repeat -> 200 released 12 with booking_ids [8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107]; then 200 released 0
W18: GET /operator/summary (ops.manager) -> 200 revenue_inr 182705; confirmed 62, cancelled 30, held 2, completed 16; busiest_route "Goa to Mumbai", busiest_route_seats 34
W19: POST /bookings {"trip_id": 22, "seats": 3} (aarav) -> 201 {"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "held", "created_at": "2026-12-01 09:00:00"}; notifications.log line written starting with "booking 111:"; GET /trips/22 shows seats_left 32
W20: POST /bookings invalid cases (seats 0; seats 7; trip_id 999; trip_id 1 already departed; valid body as ops.manager; valid body with no token) -> 422; 422; 404; 400; 403; 401
W21: POST /bookings {"trip_id": 15, "seats": 6} (aarav) four times, then GET /trips/15, then {"trip_id": 15, "seats": 1} -> 201 four times (ids 112, 113, 114, 115, amount_inr 8940 each); seats_left 0; 5th call returns 400 (0 seats left)
W22: POST /bookings/111/pay (diya), then (aarav), then (aarav) again -> 403; 200 status confirmed; 400
W23: GET /operator/summary (ops.manager) -> 200 revenue_inr 183545; confirmed 63, cancelled 30, held 6, completed 16; busiest_route "Bengaluru to Hyderabad", busiest_route_seats 47
W24: PATCH /bookings/111/status as aarav ("boarded"); as conductor.one ("completed", "held", "boarded", "boarded", "completed"); then POST /bookings/111/cancel (aarav) -> 403; 400; 422; 200 boarded; then 400; then 200 completed; 400 (a completed booking cannot be cancelled)
W25: POST /bookings/{id}/cancel (3 as dev; 18 as ishaan; 1 as rohan; 1 again as rohan; 6 as kabir; 2 as rohan) -> 200 refund_inr 740 (booking 3 departs in 21.25 hours: 50% of 1480); 200 refund_inr 2034 (36.75 hours: 90% of 2260); 200 refund_inr 0 (9 hours); 400; 200 refund_inr 0 (a held booking: no ledger row); 403 (not rohan's booking)
W26: GET /bookings?status=held (ops.manager) -> 200 total 5, ids [38, 112, 113, 114, 115]
W27: GET /bookings (aarav; conductor.one; ops.manager) -> 200 total 15 with ids [22, 27, 28, 35, 41, 62, 72, 82, 91, 106...]; 403; 200 total 115
W28: GET /operator/summary (ops.manager) -> 200 revenue_inr 180771; confirmed 59, cancelled 34, completed 17, held 5; busiest_route "Bengaluru to Hyderabad", busiest_route_seats 45

After W28: ledger table holds 105 rows, 14 of them refunds.

### Tampered JWT Rejection (401)
GET /auth/me with Authorization: Bearer <altered-token> -> 401 {"detail": "Invalid or expired token"}

### CORS Preflight Verification (OPTIONS /bookings)
OPTIONS /bookings with Origin: http://localhost:5500 and Access-Control-Request-Method: POST -> 200 OK (Access-Control-Allow-Origin: http://localhost:5500)
OPTIONS /bookings with Origin: http://evil.test and Access-Control-Request-Method: POST -> 400 Bad Request (no Access-Control-Allow-Origin header)
