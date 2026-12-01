document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("login-form");
  const emailInput = document.getElementById("email");
  const passwordInput = document.getElementById("password");
  const searchForm = document.getElementById("search-form");
  const originInput = document.getElementById("origin");
  const destinationInput = document.getElementById("destination");
  const maxFareInput = document.getElementById("max-fare");
  const messageEl = document.getElementById("message");
  const tripListEl = document.getElementById("trip-list");

  function setMessage(text) {
    messageEl.textContent = text;
  }

  function renderTrips(trips) {
    trips = Array.isArray(trips) ? trips : (trips && trips.items) || [];
    tripListEl.innerHTML = "";

    if (!trips || trips.length === 0) {
      const empty = document.createElement("p");
      empty.className = "empty";
      empty.textContent = "No matching trips found.";
      tripListEl.appendChild(empty);
      return;
    }

    trips.forEach((trip) => {
      const card = document.createElement("article");
      card.className = "trip-card";

      const title = document.createElement("h3");
      title.textContent = `${trip.origin} → ${trip.destination}`;

      const operator = document.createElement("p");
      operator.textContent = `Operator: ${trip.operator} (${trip.bus_type})`;

      const departure = document.createElement("p");
      departure.textContent = `Departure: ${trip.departure_at}`;

      const fare = document.createElement("p");
      fare.textContent = `Fare: INR ${trip.fare_inr} · Seats left: ${trip.seats_left}`;

      const bookBtn = document.createElement("button");
      bookBtn.type = "button";
      bookBtn.className = "book-btn";
      bookBtn.textContent = "Hold 1 Seat";
      bookBtn.addEventListener("click", () => handleBook(trip.id));

      card.append(title, operator, departure, fare, bookBtn);
      tripListEl.appendChild(card);
    });
  }

  async function loadTrips() {
    try {
      const trips = await apiSearchTrips({
        origin: originInput.value.trim(),
        destination: destinationInput.value.trim(),
        maxFare: maxFareInput.value.trim(),
      });
      renderTrips(trips);
    } catch (err) {
      setMessage(`Error: ${err.message}`);
    }
  }

  async function handleBook(tripId) {
    if (!getToken()) {
      setMessage("Please sign in as a passenger before holding a seat.");
      return;
    }
    try {
      const booking = await apiBookTrip(tripId, 1);
      setMessage(
        `Seat held! Booking #${booking.id} (${booking.seats} seat, INR ${booking.amount_inr}, status: ${booking.status}).`
      );
      await loadTrips();
    } catch (err) {
      setMessage(`Booking failed: ${err.message}`);
    }
  }

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const data = await apiLogin(emailInput.value.trim(), passwordInput.value);
      setToken(data.access_token);
      const user = await apiGetMe();
      if (user) {
        setMessage(`Signed in as ${user.full_name} (${user.role}).`);
      } else {
        setMessage("Signed in.");
      }
    } catch (err) {
      setMessage(`Sign-in failed: ${err.message}`);
    }
  });

  searchForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    setMessage("");
    await loadTrips();
  });

  // Load initial trips on page open
  loadTrips();
});