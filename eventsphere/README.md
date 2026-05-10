# EventSphere — Online Event Booking & Management System
**TCS iON Industry Project | Keerthi Kumar KM**

---

## Project Structure

```
eventsphere/
├── backend/                   # Python Flask REST API
│   ├── app.py                 # Main Flask application
│   ├── database.py            # Models + seed data (SQLite via SQLAlchemy)
│   ├── requirements.txt       # Python dependencies
│   ├── routes/
│   │   ├── auth.py            # Register, Login, Profile
│   │   ├── events.py          # Event CRUD
│   │   ├── bookings.py        # Book, Cancel, My Tickets
│   │   └── admin.py           # Admin dashboard, approve/reject
│   └── middleware/
│       └── auth_middleware.py # JWT token decorators
│
├── frontend/                  # HTML/CSS/JS frontend
│   ├── index.html             # Main UI
│   ├── css/styles.css         # All styles
│   └── js/
│       ├── api.js             # Fetch calls to Flask API
│       └── app.js             # UI logic, event rendering
│
├── docs/
│   ├── database_schema.md     # Table definitions
│   └── api_reference.md       # All API endpoints
│
├── .gitignore
└── README.md
```

---

## Tech Stack

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Frontend  | HTML5, CSS3, Vanilla JavaScript   |
| Backend   | Python 3, Flask                   |
| Database  | SQLite (via Flask-SQLAlchemy)     |
| Auth      | JWT (PyJWT) + bcrypt              |
| Tools     | VS Code, Postman, GitHub          |

---

## User Roles

| Role       | Permissions                                              |
|------------|----------------------------------------------------------|
| Guest      | Browse and search events                                 |
| User       | Book tickets, cancel bookings, view my tickets           |
| Organizer  | All user permissions + create events (admin approval)    |
| Admin      | Full access: approve/reject events, manage all users     |

---

## Quick Start (VS Code)

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

> API runs at: **http://127.0.0.1:5000**  
> Database `eventsphere.db` is auto-created and seeded on first run.

### 2. Frontend Setup

Open `frontend/index.html` with **Live Server** in VS Code:
- Install extension: `Ritwick Dey — Live Server`
- Right-click `index.html` → **Open with Live Server**
- App opens at `http://127.0.0.1:5500`

### 3. Test Credentials

| Role  | Email                      | Password    |
|-------|----------------------------|-------------|
| Admin | admin@eventsphere.com      | admin123    |
| User  | keerthi@example.com        | password123 |
| User  | rahul@example.com          | password123 |

---

## API Endpoints Summary

### Auth
| Method | Endpoint                   | Description         |
|--------|----------------------------|---------------------|
| POST   | /api/auth/register         | Register new user   |
| POST   | /api/auth/login            | Login               |
| GET    | /api/auth/profile          | Get profile (auth)  |
| PUT    | /api/auth/profile          | Update profile      |

### Events
| Method | Endpoint                   | Description             |
|--------|----------------------------|-------------------------|
| GET    | /api/events/               | List events (+ filters) |
| GET    | /api/events/:id            | Get single event        |
| POST   | /api/events/               | Create event (auth)     |
| PUT    | /api/events/:id            | Update event            |
| DELETE | /api/events/:id            | Delete event            |

### Bookings
| Method | Endpoint                      | Description              |
|--------|-------------------------------|--------------------------|
| POST   | /api/bookings/                | Book tickets (auth)      |
| GET    | /api/bookings/my              | My bookings (auth)       |
| POST   | /api/bookings/:id/cancel      | Cancel booking           |
| GET    | /api/bookings/ticket/:id      | Lookup by ticket ID      |

### Admin
| Method | Endpoint                          | Description          |
|--------|-----------------------------------|----------------------|
| GET    | /api/admin/dashboard              | Stats summary        |
| GET    | /api/admin/events                 | All events           |
| POST   | /api/admin/events/:id/approve     | Approve event        |
| POST   | /api/admin/events/:id/reject      | Reject event         |
| GET    | /api/admin/bookings               | All bookings         |
| GET    | /api/admin/users                  | All users            |

---

## Features Implemented

- ✅ User registration & login (JWT-based)
- ✅ Role-based access control (Guest / User / Organizer / Admin)
- ✅ Event CRUD with seat tracking
- ✅ Booking with seat validation & unique ticket ID generation
- ✅ Booking cancellation (restores seat count)
- ✅ Admin dashboard with approve/reject for events
- ✅ Search & category filtering for events
- ✅ Real-time seat availability updates
- ✅ SQLite database with seeded test data
- ✅ CORS-enabled REST API

---

## Database Schema

### users
| Column     | Type    | Notes               |
|------------|---------|---------------------|
| id         | String  | UUID primary key    |
| name       | String  | Full name           |
| email      | String  | Unique              |
| password   | String  | bcrypt hashed       |
| role       | String  | user/organizer/admin|
| phone      | String  | Optional            |
| created_at | DateTime|                     |

### events
| Column      | Type    | Notes                      |
|-------------|---------|----------------------------|
| id          | String  | UUID primary key           |
| title       | String  |                            |
| description | Text    |                            |
| category    | String  |                            |
| date        | String  |                            |
| time        | String  |                            |
| venue       | String  |                            |
| seats       | Integer | Total capacity             |
| booked      | Integer | Seats taken                |
| price       | Float   | 0 = Free                   |
| badge       | String  | trending/live/new/sold-out |
| status      | String  | pending/active/cancelled   |
| organizer_id| String  | FK → users                 |

### bookings
| Column    | Type    | Notes                    |
|-----------|---------|--------------------------|
| id        | String  | UUID primary key         |
| ticket_id | String  | Unique e.g. EVT-7821     |
| user_id   | String  | FK → users               |
| event_id  | String  | FK → events              |
| seats     | Integer |                          |
| seat_type | String  | general / vip            |
| amount    | Float   | Total paid               |
| status    | String  | active/cancelled/pending |
| booked_at | DateTime|                          |
