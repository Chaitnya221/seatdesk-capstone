# seatdesk-capstone
SeatDesk is a secure intercity bus seat-booking desk with SQLAlchemy inventory, FastAPI role-based REST API, cosine-similarity policy search, and vanilla JS client.


# PART A :

## SEED LOADER & SCHEMA

* *Seed Loader Output* - Running `python load_seed.py` twice in a row on an empty or existing database printed `loaded: {'users': 20, 'routes': 10, 'trips': 50, 'bookings': 110, 'ledger': 102}` with no duplicate rows and all passwords stored as bcrypt hashes.

## SQL REPORTS OUTPUTS (R1 - R5)

* *R1 (Route revenue summary)* - 10 rows:
  * `Bengaluru -> Chennai`: `6` bookings, `24` seats, `INR 18440`
  * `Bengaluru -> Hyderabad`: `11` bookings, `27` seats, `INR 33070`
  * `Chennai -> Bengaluru`: `9` bookings, `21` seats, `INR 12230`
  * `Goa -> Mumbai`: `16` bookings, `38` seats, `INR 37440`
  * `Hyderabad -> Bengaluru`: `7` bookings, `21` seats, `INR 27900`
  * `Hyderabad -> Pune`: `10` bookings, `18` seats, `INR 14220`
  * `Mumbai -> Goa`: `7` bookings, `17` seats, `INR 15450`
  * `Mumbai -> Pune`: `10` bookings, `29` seats, `INR 9730`
  * `Pune -> Goa`: `8` bookings, `24` seats, `INR 22100`
  * `Pune -> Mumbai`: `8` bookings, `21` seats, `INR 6620`
* *R2 (Revenue by bus type above INR 60,000)* - 2 rows: `AC Seater` (`67750`), `AC Sleeper` (`70000`). (`Non-AC Seater` totals `57450` and is excluded.)
* *R3 (Trips with zero bookings)* - 4 rows: `trip 13` (`Bengaluru -> Hyderabad`), `trip 17` (`Hyderabad -> Bengaluru`), `trip 20` (`Hyderabad -> Bengaluru`), `trip 50` (`Hyderabad -> Pune`), each with `bookings = 0`.
* *R4 (Active / non-expired holds)* - 12 rows: booking ids `8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107`.
* *R5 (Ledger totals by entry type)* - 2 rows: `charge` (`90` entries totalling `195670`), `refund` (`12` entries totalling `12965`), net `182705`.

## TASK 5

*R3* - It is supposed to interpret trips with zero bookings which is the reason why we use left join in it. For counting all the bookings we use count and used join to receive a joint output. Group by is used for grouping for aggregate as well as non aggregate values. Having is used to check only the rows where b.id in the join is equals to zero.

* *a)* An inner join between trips and bookings will result in 46 trips and it can be found out by doing select t.id from trips t join bookings b on t.id = b.trip_id group by t.id .
* *b)* Replacing the b.id in select with (*) leads to 4 rows returning 1 instead of zero because each row is counted as its own seperate count as they are grouped by different values.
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

# PART C :

## ALGORITHMS COMPLEXITY & COUNTS (algo.py)

* *merge_sorted(a, b, key)* - O(n + m) time, O(n + m) space. Single pass comparing current heads of both lists.
* *second_highest_fare(trips)* - O(n) time, O(1) space. Single pass tracking top two distinct fares.
* *duplicate_bookings(bookings)* - O(n) time, O(n) space. Single pass checking `(trip_id, passenger_id)` in a set.
* *pairs_for_budget_nested(trips, budget)* - O(n^2) time, O(1) space. Checks every unordered pair: `1225` comparisons (`50 * 49 / 2`) on the 50 seeded trips.
* *pairs_for_budget_hashed(trips, budget)* - O(n) time, O(n) space. Single pass of `50` iterations using a seen-fares dictionary and O(1) lookups for `budget - fare`.
* *cosine_similarity(a, b)* - O(d) time, O(1) space (`d = 256` dimensions). Computes dot product divided by the product of vector norms, returning `0.0` if either norm is zero.

## CHECKPOINTS C1 - C4

* *C1 & C4 Unit Checks* - `cosine_similarity([1, 0], [1, 0])` returned `1.0`; `cosine_similarity([1, 0], [0, 1])` returned `0.0`; `cosine_similarity([0, 0], [1, 1])` returned `0.0`; `cosine_similarity([1, 2, 3], [2, 4, 6])` returned `1.0`; `cosine_similarity([1, 1, 0], [1, 0, 1])` returned `0.4999999999999999` (within `1e-9` of `0.5`).
* *C2 Combined Timetable* - `GET /routes/1/timetable?operator_a=Coastline%20Express&operator_b=Highway%20Kings` returned `200` with `trip_id` order `[2, 3, 4, 5]`.
* *C3 Free-Text Trip Search* - `POST /ai/search` with `{"query": "AC sleeper from Bengaluru to Chennai under 1000"}` returned `200`; `{"query": "hello there"}` and `{"query": "Delhi to Jaipur under 500"}` both returned `502`.
* *C4 Policy Search (Refunds)* - `GET /advisories/search?q=refund+for+cancelling+a+ticket` returned `200` with top 3 ids `1` (`0.4042`), `3` (`0.3397`), `8` (`0.2981`).
* *C4 Policy Search (Luggage)* - `GET /advisories/search?q=luggage+kg+allowance` returned `200` with top 3 ids `2` (`0.6236`), `6` (`0.2722`), `3` (`0.2265`).
* *C4 Policy Search (Seat Hold)* - `GET /advisories/search?q=pay+seat+hold+within+minutes` returned `200` with top 3 ids `5` (`0.6025`), `7` (`0.2683`), `3` (`0.2631`).
* *C4 Policy Search (Child Ticket)* - `GET /advisories/search?q=child+ticket` returned `200` with top 3 ids `7` (`0.4243`), `3` (`0.2774`), `8` (`0.1826`).
* *C4 Policy Search (Validation)* - `GET /advisories/search?q=ab` returned `422`.

# RUN

* *Create and activate virtual environment* - Run `python -m venv .venv` and activate it with `source .venv/bin/activate` on Linux/macOS or `.venv\Scripts\activate` on Windows.
* *Install dependencies* - Run `pip install -r requirements.txt`.
* *Configure environment* - Run `cp .env.example .env` to create the local `.env` file with default runnable values.
* *Seed the database* - Run `python load_seed.py` to create `seatdesk.db` and load the deterministic dataset (`20` users, `10` routes, `50` trips, `110` bookings, `102` ledger entries).
* *Start the API server* - Run `uvicorn main:app --reload` so the backend listens on `http://127.0.0.1:8000`.
* *Serve the browser client* - In a second terminal inside `web/`, run `python -m http.server 5500` and open `http://localhost:5500` in the browser.

# CONFIGURATION

* *DATABASE_URL* - Defaults to `sqlite:///./seatdesk.db` for local zero-setup SQLite storage. Can be switched to a hosted PostgreSQL URL (`postgresql+psycopg://...`) by updating `.env`.
* *JWT_SECRET* - Secret signing key used to sign and verify bearer tokens issued by `POST /auth/login`.
* *JWT_ALGORITHM* - Defaults to `HS256`.
* *ACCESS_TOKEN_EXPIRE_MINUTES* - Token lifetime in minutes (defaults to `1440`).
* *LLM_MODE* - Defaults to `mock`, routing `/ai/search` and `/advisories/search` through the offline `mock_llm.py` functions without any API key or network call. Set `LLM_MODE=live` and provide `GEMINI_API_KEY` to switch to a hosted model.
* *PostgreSQL sequence note* - When loading explicit integer IDs from `seed_data.py` into PostgreSQL, sequences (`users_id_seq`, `routes_id_seq`, `trips_id_seq`, `bookings_id_seq`, `ledger_id_seq`) must be reset with `setval` to `MAX(id)` after seeding so subsequent inserts do not hit duplicate primary key errors.

# ENDPOINT TABLE

* *GET /health* - Public. Returns `200` with `{"status": "ok"}`.
* *POST /auth/register* - Public. Registers a new passenger and returns `201` with `access_token` and `token_type`, or `409` if the email already exists and `422` on invalid input.
* *POST /auth/login* - Public. Authenticates email and password and returns `200` with `access_token` and `token_type`, or `401` on wrong credentials.
* *GET /auth/me* - Authenticated (`passenger`, `conductor`, `operator`). Returns `200` with the current user profile (without `password_hash`), or `401` if missing/invalid token.
* *GET /routes* - Public. Returns `200` with all 10 routes ordered by `id`.
* *GET /trips* - Public. Filters upcoming trips by `origin`, `destination`, `max_fare`, and `bus_type` with pagination (`limit`, `offset`) and live `seats_left`. Returns `200`, or `422` on invalid query parameters.
* *POST /bookings* - `passenger` only. Holds seats on an upcoming trip and returns `201`, or `400` (past trip / not enough seats), `401` (unauthenticated), `403` (wrong role), `404` (trip not found).
* *POST /bookings/{id}/pay* - `passenger` only (booking owner). Confirms an active hold and writes a `charge` ledger entry. Returns `200`, or `400` (expired hold / invalid status), `401`, `403` (wrong role or another passenger's booking), `404`.
* *POST /bookings/{id}/cancel* - `passenger` only (booking owner). Cancels a booking and writes a `90%`, `50%`, or `0%` `refund` ledger entry based on hours before `DESK_NOW`. Returns `200`, or `400` (already cancelled/completed/departed), `401`, `403`, `404`.
* *POST /bookings/{id}/board* - `conductor` only. Marks a confirmed booking as `boarded`. Returns `200`, or `400` (not confirmed), `401`, `403`, `404`.
* *GET /bookings/me* - `passenger` only. Returns `200` with the authenticated passenger's bookings, or `401` / `403`.
* *GET /ops/summary* - `operator` only. Returns `200` with corridor totals (`total_bookings`, `confirmed_bookings`, `held_bookings`, `cancelled_bookings`, `completed_bookings`, `boarded_bookings`, `total_charged_inr`, `total_refunded_inr`, `net_revenue_inr`), or `401` / `403`.
* *GET /routes/{route_id}/timetable* - Public. Merges sorted trips for `operator_a` and `operator_b` on a route using `merge_sorted`. Returns `200`, or `404` if route does not exist.
* *POST /ai/search* - Public. Parses free-text trip queries via `mock_llm.py` and searches upcoming trips. Returns `200`, `422` on empty query, or `502` when the model returns an empty/unparseable reply.
* *GET /advisories/search* - Public. Ranks policy advisories by `cosine_similarity` against query embeddings. Returns `200` with top 3 matches, or `422` when `q` is shorter than 3 characters.

# PART D :

## FRONTEND CHECKPOINTS F1 - F10

* *F1* - Opened `http://localhost:5500` on a fresh database; rendered `10` trip cards and `#message` showed `40 trips found`.
* *F2* - Submitted `origin = Pune` and `destination = Goa`; sent `GET /trips?origin=Pune&destination=Goa`, rendered `4` cards, `#message` showed `4 trips found`, and the first card title was `Pune to Goa`.
* *F3* - Submitted `max-fare = abc` and then `0`; `#message` showed `Max fare must be a positive whole number` both times with no network request sent.
* *F4* - Cleared `origin` and `destination` and submitted `max-fare = 600`; `#message` showed `12 trips found` and rendered `10` cards.
* *F5* - Submitted `origin = Delhi` with other fields empty; rendered no cards and a single `<p class="empty">No trips found</p>` element inside `#trip-list`.
* *F6* - Searched `Pune` to `Goa` while signed out and clicked the book button; `#message` showed `Please log in first` with no network request sent.
* *F7* - Submitted sign-in for `diya@mail.test` with a wrong password; `#message` showed `Wrong email or password` and nothing was stored under `seatdesk_token` in `localStorage`.
* *F8* - Signed in as `diya@mail.test` with `SeatDesk@2026`; `#message` showed `Logged in as diya@mail.test` and a three-part JWT token was stored under `seatdesk_token`.
* *F9* - Clicked the book button on the first `Pune to Goa` card (`trip 42`); after the reload completed, `#message` remained `Seat held: booking #111, INR 620`.
* *F10* - Inspected the updated first `Pune to Goa` card (`trip 42`); its `seats left` count decreased from `41` to `40`.
