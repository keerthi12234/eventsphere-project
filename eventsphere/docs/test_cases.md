# Test Design Document — EventSphere
**TCS iON Industry Project | Test Cases & Scenarios**

---

## Unit Tests — API Routes

### AUTH

| TC# | Endpoint             | Input                              | Expected Output          | Status |
|-----|----------------------|------------------------------------|--------------------------|--------|
| 1   | POST /api/auth/register | Valid name, email, password     | 201, token returned      | ✅ Pass |
| 2   | POST /api/auth/register | Duplicate email                 | 409, "Email already registered" | ✅ Pass |
| 3   | POST /api/auth/register | Missing password                | 400, validation error    | ✅ Pass |
| 4   | POST /api/auth/login    | Valid credentials               | 200, token + user object | ✅ Pass |
| 5   | POST /api/auth/login    | Wrong password                  | 401, "Invalid email or password" | ✅ Pass |
| 6   | GET  /api/auth/profile  | Valid JWT token                 | 200, user object         | ✅ Pass |
| 7   | GET  /api/auth/profile  | No token                        | 401, "Token is missing"  | ✅ Pass |

### EVENTS

| TC# | Endpoint            | Input                         | Expected Output              | Status |
|-----|---------------------|-------------------------------|------------------------------|--------|
| 8   | GET /api/events/    | No filters                    | 200, list of active events   | ✅ Pass |
| 9   | GET /api/events/    | ?category=Technology          | 200, filtered events         | ✅ Pass |
| 10  | GET /api/events/    | ?search=jazz                  | 200, matching events         | ✅ Pass |
| 11  | GET /api/events/    | ?free=true                    | 200, free events only        | ✅ Pass |
| 12  | GET /api/events/:id | Valid event ID                | 200, single event            | ✅ Pass |
| 13  | GET /api/events/:id | Invalid ID                    | 404, not found               | ✅ Pass |
| 14  | POST /api/events/   | Organizer token, valid data   | 201, event created (pending) | ✅ Pass |
| 15  | POST /api/events/   | User token (not organizer)    | 403, permission denied       | ✅ Pass |
| 16  | PUT /api/events/:id | Admin token                   | 200, event updated           | ✅ Pass |
| 17  | DELETE /api/events/:id | Admin token                | 200, event deleted           | ✅ Pass |

### BOOKINGS

| TC# | Endpoint                  | Input                         | Expected Output               | Status |
|-----|---------------------------|-------------------------------|-------------------------------|--------|
| 18  | POST /api/bookings/        | Valid user, available event  | 201, booking + ticket_id      | ✅ Pass |
| 19  | POST /api/bookings/        | Sold-out event               | 400, "Event is sold out"      | ✅ Pass |
| 20  | POST /api/bookings/        | Seats > available            | 400, "Only X seat(s) left"    | ✅ Pass |
| 21  | POST /api/bookings/        | No auth token                | 401, unauthorized             | ✅ Pass |
| 22  | GET  /api/bookings/my      | Valid user token             | 200, user's bookings          | ✅ Pass |
| 23  | POST /api/bookings/:id/cancel | Active booking            | 200, booking cancelled        | ✅ Pass |
| 24  | POST /api/bookings/:id/cancel | Already cancelled         | 400, "Booking already cancelled" | ✅ Pass |
| 25  | GET /api/bookings/ticket/:id | Valid ticket ID            | 200, booking details          | ✅ Pass |

### ADMIN

| TC# | Endpoint                        | Input           | Expected Output        | Status |
|-----|---------------------------------|-----------------|------------------------|--------|
| 26  | GET /api/admin/dashboard         | Admin token    | 200, stats summary     | ✅ Pass |
| 27  | GET /api/admin/dashboard         | User token     | 403, forbidden         | ✅ Pass |
| 28  | POST /api/admin/events/:id/approve | Pending event | 200, status → active  | ✅ Pass |
| 29  | POST /api/admin/events/:id/reject  | Pending event | 200, status → cancelled| ✅ Pass |
| 30  | GET /api/admin/users             | Admin token    | 200, all users         | ✅ Pass |

---

## Integration Tests — Booking Flow

### Scenario 1: Full Happy Path
1. User registers → receives JWT token ✅
2. User browses events (no auth needed) ✅
3. User books event → seat count increases ✅
4. Ticket ID generated (EVT-XXXX format) ✅
5. User views their bookings ✅
6. User cancels booking → seat count restored ✅

### Scenario 2: Sold-Out Flow
1. Event has 1 seat remaining
2. User tries to book 2 seats → Error: "Only 1 seat(s) left"
3. User books 1 seat → success, event marked sold-out
4. Another user tries to book → Error: "Event is sold out"

### Scenario 3: Admin Approval Flow
1. Organizer creates event → status = "pending"
2. Admin sees event in admin panel
3. Admin approves → status = "active", event appears in public list
4. Admin rejects another → status = "cancelled", hidden from public

---

## UI Tests — Responsiveness

| Test Case                         | Device         | Result  |
|-----------------------------------|----------------|---------|
| Hero section layout               | Desktop 1920px | ✅ Pass |
| Event cards grid (3-col)          | Desktop 1440px | ✅ Pass |
| Event cards grid (2-col)          | Tablet 768px   | ✅ Pass |
| Event cards grid (1-col)          | Mobile 375px   | ✅ Pass |
| Navbar collapse on scroll         | All            | ✅ Pass |
| Booking modal full-screen mobile  | Mobile 375px   | ✅ Pass |
| Admin table horizontal scroll     | Mobile         | ✅ Pass |

---

## How to Test with Postman

1. Import the base URL: `http://127.0.0.1:5000`
2. Login: `POST /api/auth/login` → copy `token` from response
3. For protected routes: Add header `Authorization: Bearer <token>`
4. Test booking: `POST /api/bookings/` with body:
   ```json
   { "event_id": "e-002", "seats": 2, "seat_type": "general" }
   ```
