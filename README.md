# seatdesk-capstone
SeatDesk is a secure intercity bus seat-booking desk with SQLAlchemy inventory, FastAPI role-based REST API, cosine-similarity policy search, and vanilla JS client.

---

# PART A :

## TASK 5

> **R3** - It is supposed to interpret trips with zero bookings which is the reason why we use left join in it. For counting all the bookings we use count and used join to receive a joint output. Group by is used for grouping for aggregate as well as non aggregate values. Having is used to check only the rows where b.id in the join is equals to zero.

* **a)** An inner join between trips and bookings will result in 46 trips and it can be found out by doing `select t.id from trips t join bookings b on t.id = b.trip_id group by t.id`.
* **b)** Replacing the `b.id` in select with `(*)` leads to 4 rows returning 1 instead of zero because each row is counted as its own seperate count as they are grouped by different values.

---

# PART B :

## CHECKPOINTS W01 - W28

* **W01** - `GET /health` returned `200` with `{"status": "ok"}`.

* **W02** - `POST /auth/login` with `aarav@mail.test` and wrong password returned `401`.

* **W03** - `GET /auth/me` as `aarav` returned `200` with `{"id": 5, "email": "aarav@mail.test", "full_name": "Aarav Rao", "role": "passenger"}` and no `password_hash`.

* **W04** - `GET /auth/me` without a token returned `401`.

* **W05** - `POST /auth/register` with `{"email": "new.user@mail.test", "password": "Password1!", "full_name": "New User"}` returned `201` with `access_token` and `token_type`.

* **W06** - `POST /auth/register` with the same email again returned `400`.

* **W07** - `POST /auth/register` with `{"password": "short"}` returned `422`.

* **W08** - `GET /trips` returned `200` with `total` `40`, `page` `1`, `limit` `10`, ids `[2, 3, 4, 5, 7, 8, 9, 10, 12, 13]`, `X-Process-Time` header present, and first item `{"id": 2, "origin": "Bengaluru", "destination": "Chennai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Sleeper", "fare_inr": 920, "seats_left": 26}`.

* **W09** - `GET /trips?origin=Pune&destination=Goa` returned `200` with `total` `4` and ids `[42, 43, 44, 45]`.

* **W10** - `GET /trips?max_fare=600` returned `200` with `total` `12` and ids `[5, 8, 9, 10, 22, 23, 24, 25, 27, 28]`.

* **W11** - `GET /trips?origin=pune&destination=goa&max_fare=800` returned `200` with `total` `2` and ids `[42, 43]`.

* **W12** - `GET /trips?page=2&limit=15` returned `200` with `total` `40`, `page` `2`, `limit` `15`, and ids `[20, 22, 23, 24, 25, 27, 28, 29, 30, 32, 33, 34, 35, 37, 38]`.

* **W13** - `GET /trips?max_fare=0` and `GET /trips?limit=51` both returned `422`.

* **W14** - `GET /trips/22` returned `200` (Pune to Mumbai, `departure_at` `2026-12-01 18:00:00`, `AC Seater`, `fare_inr` `260`, `seats_left` `35`), and `GET /trips/999` returned `404`.

* **W15** - `GET /operator/summary` as `aarav` returned `403`.

* **W16** - `GET /operator/summary` as `ops.manager@seatdesk.test` returned `200` with `revenue_inr` `182705`, `confirmed` `62`, `cancelled` `18`, `held` `14`, `completed` `16`, `busiest_route` `"Goa to Mumbai"`, and `busiest_route_seats` `38`.

* **W17** - `POST /operator/release-stale-holds` as `ops.manager` returned `200` with `released` `12` and `booking_ids` `[8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107]`; repeating it returned `200` with `released` `0`.

* **W18** - `GET /operator/summary` as `ops.manager` returned `200` with `revenue_inr` `182705`, `confirmed` `62`, `cancelled` `30`, `held` `2`, `completed` `16`, `busiest_route` `"Goa to Mumbai"`, and `busiest_route_seats` `34`.

* **W19** - `POST /bookings` `{"trip_id": 22, "seats": 3}` as `aarav` returned `201` with `{"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "held", "created_at": "2026-12-01 09:00:00"}`, wrote a line starting with `booking 111:` to `notifications.log`, and `GET /trips/22` showed `seats_left` `32`.

* **W20** - `POST /bookings` invalid cases (`seats` `0`; `seats` `7`; `trip_id` `999`; `trip_id` `1` departed; valid body as `ops.manager`; valid body with no token) returned `422`, `422`, `404`, `400`, `403`, and `401`.

* **W21** - `POST /bookings` `{"trip_id": 15, "seats": 6}` as `aarav` four times returned `201` four times (ids `112, 113, 114, 115`, `amount_inr` `8940` each), `GET /trips/15` showed `seats_left` `0`, and a 5th call with `seats: 1` returned `400`.

* **W22** - `POST /bookings/111/pay` as `diya` returned `403`, as `aarav` returned `200` with `status` `"confirmed"`, and as `aarav` again returned `400`.

* **W23** - `GET /operator/summary` as `ops.manager` returned `200` with `revenue_inr` `183545`, `confirmed` `63`, `cancelled` `30`, `held` `6`, `completed` `16`, `busiest_route` `"Bengaluru to Hyderabad"`, and `busiest_route_seats` `47`.

* **W24** - `PATCH /bookings/111/status` as `aarav` (`"boarded"`) returned `403`; as `conductor.one` (`"completed"`, `"held"`, `"boarded"`, `"boarded"`, `"completed"`) returned `400`, `422`, `200` (`boarded`), `400`, `200` (`completed`); then `POST /bookings/111/cancel` as `aarav` returned `400`.

* **W25** - `POST /bookings/{id}/cancel` (`3` as `dev`; `18` as `ishaan`; `1` as `rohan`; `1` again as `rohan`; `6` as `kabir`; `2` as `rohan`) returned `200` (`refund_inr` `740`), `200` (`refund_inr` `2034`), `200` (`refund_inr` `0`), `400`, `200` (`refund_inr` `0`), and `403`.

* **W26** - `GET /bookings?status=held` as `ops.manager` returned `200` with `total` `5` and ids `[38, 112, 113, 114, 115]`.

* **W27** - `GET /bookings` returned `200` (`total` `15`, ids `[22, 27, 28, 35, 41, 62, 72, 82, 91, 106...]`) for `aarav`, `403` for `conductor.one`, and `200` (`total` `115`) for `ops.manager`.

* **W28** - `GET /operator/summary` as `ops.manager` returned `200` with `revenue_inr` `180771`, `confirmed` `59`, `cancelled` `34`, `completed` `17`, `held` `5`, `busiest_route` `"Bengaluru to Hyderabad"`, and `busiest_route_seats` `45`.

* **Database state after W28** - `ledger` table holds `105` rows total, with `14` of them `refund` entries.

## SECURITY & CORS VERIFICATION

* **Tampered JWT** - `GET /auth/me` with a modified token signature returns `401` (`{"detail": "Invalid or expired token"}`).

* **CORS Preflight (`OPTIONS /bookings`)** - `Origin: http://localhost:5500` returns `200` with `Access-Control-Allow-Origin: http://localhost:5500`; `Origin: http://evil.test` returns `400` with no `Access-Control-Allow-Origin` header.
