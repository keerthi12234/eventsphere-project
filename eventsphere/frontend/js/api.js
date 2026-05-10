// api.js — All fetch calls to the Flask backend

const BASE_URL = 'http://127.0.0.1:5000/api';

// ─── Token helpers ────────────────────────────────────────
function getToken()         { return localStorage.getItem('token'); }
function setToken(t)        { localStorage.setItem('token', t); }
function clearToken()       { localStorage.removeItem('token'); localStorage.removeItem('user'); }
function setUser(u)         { localStorage.setItem('user', JSON.stringify(u)); }
function getUser()          { try { return JSON.parse(localStorage.getItem('user')); } catch { return null; } }
function isLoggedIn()       { return !!getToken(); }
function isAdmin()          { const u = getUser(); return u && u.role === 'admin'; }

function authHeaders() {
  return { 'Content-Type': 'application/json', 'Authorization': `Bearer ${getToken()}` };
}

// ─── Auth ─────────────────────────────────────────────────
async function apiRegister(name, email, password, phone = '', role = 'user') {
  const res = await fetch(`${BASE_URL}/auth/register`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password, phone, role })
  });
  return res.json();
}

async function apiLogin(email, password) {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  const data = await res.json();
  if (data.token) { setToken(data.token); setUser(data.user); }
  return data;
}

async function apiGetProfile() {
  const res = await fetch(`${BASE_URL}/auth/profile`, { headers: authHeaders() });
  return res.json();
}

function apiLogout() { clearToken(); }

// ─── Events ───────────────────────────────────────────────
async function apiGetEvents({ category = '', search = '', free = false, status = 'active' } = {}) {
  const params = new URLSearchParams({ status });
  if (category) params.set('category', category);
  if (search)   params.set('search', search);
  if (free)     params.set('free', 'true');
  const res = await fetch(`${BASE_URL}/events/?${params}`);
  return res.json();
}

async function apiGetEvent(id) {
  const res = await fetch(`${BASE_URL}/events/${id}`);
  return res.json();
}

async function apiCreateEvent(eventData) {
  const res = await fetch(`${BASE_URL}/events/`, {
    method: 'POST', headers: authHeaders(), body: JSON.stringify(eventData)
  });
  return res.json();
}

async function apiUpdateEvent(id, eventData) {
  const res = await fetch(`${BASE_URL}/events/${id}`, {
    method: 'PUT', headers: authHeaders(), body: JSON.stringify(eventData)
  });
  return res.json();
}

async function apiDeleteEvent(id) {
  const res = await fetch(`${BASE_URL}/events/${id}`, {
    method: 'DELETE', headers: authHeaders()
  });
  return res.json();
}

// ─── Bookings ─────────────────────────────────────────────
async function apiBookEvent(eventId, seats, seatType = 'general') {
  const res = await fetch(`${BASE_URL}/bookings/`, {
    method: 'POST', headers: authHeaders(),
    body: JSON.stringify({ event_id: eventId, seats, seat_type: seatType })
  });
  return res.json();
}

async function apiMyBookings() {
  const res = await fetch(`${BASE_URL}/bookings/my`, { headers: authHeaders() });
  return res.json();
}

async function apiCancelBooking(bookingId) {
  const res = await fetch(`${BASE_URL}/bookings/${bookingId}/cancel`, {
    method: 'POST', headers: authHeaders()
  });
  return res.json();
}

// ─── Admin ────────────────────────────────────────────────
async function apiAdminDashboard() {
  const res = await fetch(`${BASE_URL}/admin/dashboard`, { headers: authHeaders() });
  return res.json();
}

async function apiAdminAllEvents() {
  const res = await fetch(`${BASE_URL}/admin/events`, { headers: authHeaders() });
  return res.json();
}

async function apiAdminAllBookings() {
  const res = await fetch(`${BASE_URL}/admin/bookings`, { headers: authHeaders() });
  return res.json();
}

async function apiAdminAllUsers() {
  const res = await fetch(`${BASE_URL}/admin/users`, { headers: authHeaders() });
  return res.json();
}

async function apiApproveEvent(eventId) {
  const res = await fetch(`${BASE_URL}/admin/events/${eventId}/approve`, {
    method: 'POST', headers: authHeaders()
  });
  return res.json();
}

async function apiRejectEvent(eventId) {
  const res = await fetch(`${BASE_URL}/admin/events/${eventId}/reject`, {
    method: 'POST', headers: authHeaders()
  });
  return res.json();
}
