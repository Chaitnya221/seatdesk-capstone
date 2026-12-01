const API_BASE = "http://127.0.0.1:8000";

function getToken() {
  return localStorage.getItem("seatdesk_token");
}

function setToken(token) {
  if (token) {
    localStorage.setItem("seatdesk_token", token);
  } else {
    localStorage.removeItem("seatdesk_token");
  }
}

async function apiLogin(email, password) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Login failed");
  }
  return data;
}

async function apiGetMe() {
  const token = getToken();
  if (!token) return null;
  const res = await fetch(`${API_BASE}/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) {
    setToken(null);
    return null;
  }
  return res.json();
}

async function apiSearchTrips({ origin, destination, maxFare }) {
  const params = new URLSearchParams();
  if (origin) params.set("origin", origin);
  if (destination) params.set("destination", destination);
  if (maxFare) params.set("max_fare", maxFare);

  const query = params.toString();
  const url = query ? `${API_BASE}/trips?${query}` : `${API_BASE}/trips`;

  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Failed to fetch trips");
  }
  return data;
}

async function apiBookTrip(tripId, seats = 1) {
  const token = getToken();
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}/bookings`, {
    method: "POST",
    headers,
    body: JSON.stringify({ trip_id: tripId, seats }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Booking failed");
  }
  return data;
}
