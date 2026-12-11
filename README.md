# EventPulse — Event Ticket Booking System

A full-stack **Event Ticket Booking System** built with **Python (Django + Django REST Framework + SimpleJWT)**, **PostgreSQL**, and **React + Tailwind CSS**, developed following **Test-Driven Development (TDD)** with a Red-Green-Refactor Git commit history.

---

## Key Features

### Backend API (Django + DRF + PostgreSQL)
- **JWT Authentication (`accounts`):**
  - `POST /api/auth/register` — Register a regular user (rejects duplicate usernames/emails and blocks admin privilege escalation).
  - `POST /api/auth/login` — Authenticate using username or email and receive JWT `access`/`refresh` tokens plus user profile.
  - `GET /api/auth/me` — Retrieve the authenticated user's profile.
- **Event Management & Search (`events`):**
  - `GET /api/events` — List all upcoming events ordered chronologically.
  - `GET /api/events/search` — Filter upcoming events by `name`, `venue`, `category`, `date_from`/`date_to`, and `min_price`/`max_price`.
  - `POST /api/events` — Create an event *(Admin only)* with case-insensitive unique `event_code` enforcement.
  - `PUT /api/events/:id` — Update event details *(Admin only)*.
  - `DELETE /api/events/:id` — Delete an event *(Admin only)*.
- **Transactional Bookings & Seat Inventory (`bookings`):**
  - `POST /api/events/:id/book` — Atomically book tickets (`{ "tickets": N }`) using `transaction.atomic()` and `select_for_update()`, rejecting invalid counts, overselling, or past events, and snapshotting `total_price` at booking time.
  - `POST /api/events/:id/add-seats` — Atomically add seats to an event *(Admin only)*.
  - `GET /api/bookings/me` — View the logged-in user's bookings with event metadata and `can_cancel` state.
  - `POST /api/bookings/:id/cancel` — Cancel an owned, confirmed booking prior to event start, restoring seats atomically and preventing double cancellation.

### Frontend SPA (React + Vite + Tailwind CSS)
- **Sign In & Registration** with quick demo credential helpers (`demo` / `admin`).
- **Upcoming Events Dashboard** displaying live seat availability, category styling, multi-criteria search/filtering, and disabled booking states for sold-out or past events.
- **Interactive Booking Modal** with ticket stepper and live total price calculation.
- **My Bookings Page** showing confirmed and cancelled reservations with one-click cancellation for eligible bookings.
- **Admin Console** for creating, updating, deleting events, toggling past events, and adding seats.

---

## Project Structure

```text
incubyte_event-ticket-system/
├── backend/
│   ├── accounts/          # Custom User model, JWT registration/login/me
│   ├── events/            # Event model, permissions, search filters, seed_demo
│   ├── bookings/          # Booking model, transactional booking/cancel services
│   ├── config/            # Django settings, PostgreSQL config, root URLs
│   ├── conftest.py        # Shared pytest fixtures
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/           # Fetch API client & token storage
│   │   ├── components/    # AuthPage, Navbar, EventCard, BookingModal, MyBookingsPage, AdminPanel
│   │   ├── utils/         # Currency, date, and category helpers
│   │   └── __tests__/     # Vitest component tests
│   └── package.json
├── docs/
│   ├── screenshots/       # Application screenshots
│   └── test-report.md     # Full pytest + Vitest execution report
└── prompts/               # Raw AI session chat history exports
```

---

## Local Setup & Running Instructions

### Prerequisites
- **Python 3.12+**
- **PostgreSQL** (running locally on port `5432`)
- **Node.js 20+** and **npm**

### 1. Database Setup (PostgreSQL)
Create a PostgreSQL database named `incubyte_event_tickets`:
```sql
CREATE DATABASE incubyte_event_tickets;
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` from the example file and set your PostgreSQL credentials:
```bash
cp .env.example .env
```

Run migrations, seed sample data, and start the Django server:
```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

Demo accounts created by `seed_demo`:
- **Admin:** `admin` / `Admin123!`
- **Regular User:** `demo` / `DemoUser123!`

### 3. Frontend Setup
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173/` (or `http://localhost:5173/`) in your browser. Vite proxies `/api` requests automatically to `http://127.0.0.1:8000`.

### 4. Running Tests
Backend (`pytest` against PostgreSQL):
```bash
cd backend
.\.venv\Scripts\pytest.exe --cov=accounts --cov=events --cov=bookings --cov-report=term-missing
```

Frontend (`Vitest`):
```bash
cd frontend
npm test
```

See the full captured results in [docs/test-report.md](docs/test-report.md).

---

## Screenshots

### Admin Event Console
![Admin Event Console](docs/screenshots/05-admin-console.png)

---

## My AI Usage

### AI Tools Used
- **Antigravity (Gemini):** Used throughout the development lifecycle as a pair-programming assistant.

### How AI Was Used
1. **Architecture & TDD Planning:** Designed the modular Django app layout (`accounts`, `events`, `bookings`), PostgreSQL schema, and Red-Green-Refactor test plan before writing production code.
2. **Test-First Implementation:** Drafted comprehensive `pytest` cases first for authentication, event CRUD/search, and transactional booking/cancellation rules, verified failing runs (Red), and then implemented serializers, views, and row-locked services (Green) followed by service refactoring.
3. **Frontend Scaffolding & Styling:** Built the React + Tailwind CSS SPA components (`AuthPage`, `SearchFilterBar`, `EventCard`, `BookingModal`, `MyBookingsPage`, `AdminPanel`) and Vitest component tests.
4. **End-to-End Verification & Debugging:** Caught a Vite dev server CLI flag parsing issue on Windows PowerShell and verified the full auth → booking → cancellation → admin flows against the live PostgreSQL backend.

### Reflection on Impact
Using an AI coding partner accelerated boilerplate setup and helped surface subtle edge cases early—such as preventing `True`/`1.5` from passing integer ticket validation in JSON payloads, enforcing case-insensitive `event_code` uniqueness, supporting optional trailing slashes in Django URLs, and locking `Event` rows via `select_for_update()` inside `transaction.atomic()`. Every generated module and test suite was verified by executing `pytest` against PostgreSQL, running `vitest`, and testing the live UI in a browser.
