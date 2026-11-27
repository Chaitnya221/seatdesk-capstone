# seatdesk-capstone
SeatDesk is a secure intercity bus seat-booking desk with SQLAlchemy inventory, FastAPI role-based REST API, cosine-similarity policy search, and vanilla JS client.

---

# PART A

## TASK 5 :-

> **R3** - It is supposed to interpret trips with zero bookings which is the reason why we use left join in it. For counting all the bookings we use count and used join to receive a joint output. Group by is used for grouping for aggregate as well as non aggregate values. Having is used to check only the rows where b.id in the join is equals to zero.

* **a)** An inner join between trips and bookings will result in 46 trips and it can be found out by doing `select t.id from trips t join bookings b on t.id = b.trip_id group by t.id`.
* **b)** Replacing the `b.id` in select with `(*)` leads to 4 rows returning 1 instead of zero because each row is counted as its own seperate count as they are grouped by different values.
