const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "/api";

const TOKEN_STORAGE_KEY = "eventpulse_access_token";
const USER_STORAGE_KEY = "eventpulse_user";

export function getStoredToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function getStoredUser() {
  const raw = localStorage.getItem(USER_STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function saveAuthSession(accessToken, user) {
  localStorage.setItem(TOKEN_STORAGE_KEY, accessToken);
  localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
}

export function clearAuthSession() {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
  localStorage.removeItem(USER_STORAGE_KEY);
}

function extractErrorMessage(payload, fallbackMessage) {
  if (!payload) return fallbackMessage;
  if (typeof payload === "string") return payload;
  if (payload.detail) return payload.detail;
  if (typeof payload === "object") {
    const messages = Object.entries(payload).map(([field, value]) => {
      const text = Array.isArray(value) ? value.join(", ") : String(value);
      return field === "non_field_errors" ? text : `${field}: ${text}`;
    });
    if (messages.length > 0) return messages.join(" | ");
  }
  return fallbackMessage;
}

async function request(path, { method = "GET", body, params, auth = true } = {}) {
  let url = `${API_BASE_URL}${path}`;
  if (params) {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && String(value).trim() !== "") {
        searchParams.append(key, String(value).trim());
      }
    });
    const queryString = searchParams.toString();
    if (queryString) url += `?${queryString}`;
  }

  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getStoredToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (response.status === 204) {
    return null;
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json();
  }

  if (!response.ok) {
    const error = new Error(
      extractErrorMessage(data, `Request failed (${response.status})`)
    );
    error.status = response.status;
    error.data = data;
    throw error;
  }

  return data;
}

export const api = {
  register: (payload) =>
    request("/auth/register", { method: "POST", body: payload, auth: false }),
  login: (payload) =>
    request("/auth/login", { method: "POST", body: payload, auth: false }),
  me: () => request("/auth/me"),

  listEvents: (params) => request("/events", { params }),
  searchEvents: (params) => request("/events/search", { params }),
  createEvent: (payload) =>
    request("/events", { method: "POST", body: payload }),
  updateEvent: (id, payload) =>
    request(`/events/${id}`, { method: "PUT", body: payload }),
  deleteEvent: (id) =>
    request(`/events/${id}`, { method: "DELETE" }),

  bookEvent: (id, tickets) =>
    request(`/events/${id}/book`, { method: "POST", body: { tickets } }),
  addSeats: (id, seats) =>
    request(`/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  myBookings: () => request("/bookings/me"),
  cancelBooking: (id) =>
    request(`/bookings/${id}/cancel`, { method: "POST" }),
};
