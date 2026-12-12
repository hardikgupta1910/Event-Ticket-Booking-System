# Event Ticket Booking System

A full-stack event ticket booking application that allows users to discover upcoming events, search and filter events, book tickets, manage bookings, and cancel reservations. Administrators can create, update, delete, and manage event seat availability.

## Features

### User Features
- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- Search events by name and venue.
- Filter events by category, date, and ticket price.
- Book multiple tickets for an event.
- View personal booking history.
- Cancel eligible bookings.
- Automatic seat restoration after successful cancellation.

### Admin Features
- Role-based access control.
- Create new events.
- Update existing event details.
- Delete events without booking history.
- Add additional seats to existing events.
- Manage event availability.

### Booking and Security
- Secure password hashing.
- JWT authentication.
- Role-based authorization for administrative operations.
- Server-side ticket price calculation.
- Database transactions for booking operations.
- Row-level locking to prevent overselling during concurrent bookings.
- Validation for ticket quantities and event dates.
- Prevention of duplicate booking cancellations.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Password Security | Argon2 |
| API Documentation | Swagger UI |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
Event-Ticket-Booking-System/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── events.py
│   │   │   └── bookings.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── event.py
│   │   │   └── booking.py
│   │   │
│   │   ├── utils/
│   │   │   └── security.py
│   │   │
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── models.py
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── index.html
│
├── prompts/
│   └── AI conversation history files
│
└── README.md
```

## Prerequisites

Install the following before running the project:

- Python 3.12 or later
- Node.js and npm
- MySQL 8.0 or later
- Git

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/event-ticket-booking-system.git

cd event-ticket-booking-system
```

Replace `hardikgupta1910` with your GitHub username.

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Database Configuration

Create the required MySQL databases:

```sql
CREATE DATABASE event_booking;
CREATE DATABASE event_booking_test;
```

Create your environment configuration file using `.env.example` as a reference:

```powershell
Copy-Item .env.example .env
```

Configure the database connection, JWT settings, and other required environment variables in `backend/.env`.

**Important:** Never commit your `.env` file or expose database credentials and secret keys.

### 4. Run Database Migrations

From the backend directory:

```bash
alembic upgrade head
```

This applies the database migrations and creates the required tables.

### 5. Start the Backend Server

```bash
uvicorn app.main:app --reload
```

Backend runs at:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### 6. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

## API Endpoints

All assessment-compatible endpoints are available under the `/api` prefix.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Authenticate a user |
| GET | `/api/auth/me` | Get current user details |

### Events

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/events/` | Create an event (Admin) |
| GET | `/api/events/` | List upcoming events |
| GET | `/api/events/search` | Search and filter events |
| GET | `/api/events/{event_id}` | Get event details |
| PUT | `/api/events/{event_id}` | Update an event (Admin) |
| DELETE | `/api/events/{event_id}` | Delete an event (Admin) |
| POST | `/api/events/{event_id}/add-seats` | Add event seats (Admin) |
| POST | `/api/events/{event_id}/book` | Book event tickets |

### Bookings

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/bookings/` | Create a booking |
| GET | `/api/bookings/me` | Get current user's bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Cancel a booking |

The application also retains `/api/bookings/my` for compatibility with the frontend.

### Booking Request Example

```json
{
  "tickets": 2
}
```

For `POST /api/events/{event_id}/book`, the event ID is included in the URL.

For `POST /api/bookings/`, the request body must include both `event_id` and `tickets`.

## Running Tests

The backend test suite uses Pytest.

From the backend directory, activate the virtual environment and execute:

```bash
pytest -v
```

The test database must be configured separately using the `TEST_DATABASE_URL` environment variable. Ensure it points to `event_booking_test`, not the development database.

### Latest Test Result

**63 tests passed.**

The test suite covers application functionality, database operations, models, schemas, authentication, security, and API integration.

Run the test suite again before submission to capture the final result.

## Production Build

To create a production build of the React frontend:

```bash
cd frontend
npm run build
```

The generated production files are placed in the `dist/` directory.


## Screenshots

### Homepage

![Eventora Homepage](screenshots/homepage-1.png)

![Homepage Footer](screenshots/homepage-2.png)

### Authentication

**Login**

![Login](screenshots/login.png)

**Registration**

![Registration](screenshots/register.png)

### Ticket Booking

![Ticket Booking](screenshots/ticket-booking.png)

### My Bookings

![My Bookings](screenshots/my-bookings.png)

### Admin Event Management

![Event Creation](screenshots/event-creation-1.png)

![Event Management](screenshots/event-creation-2.png)



Suggested screenshots:

- Login and registration.
- Upcoming events listing.
- Event search and filtering.
- Ticket booking.
- My Bookings.
- Admin event management.

<!-- Add screenshot references here after creating the screenshots folder. -->

## My AI Usage

AI tools were used as development assistants during the implementation of this project.

### AI Tools Used
- ChatGPT
- Perplexity

### How AI Was Used
- Assisted with backend implementation and debugging.
- Helped design and review API endpoints.
- Assisted with writing and improving automated tests.
- Helped identify issues in booking logic and concurrent seat management.
- Assisted with frontend component implementation and UI debugging.
- Helped review authentication, authorization, and API integration.

### Developer Contributions
- Designed and implemented the application structure.
- Developed the FastAPI backend and React frontend.
- Implemented database models, schemas, and migrations.
- Integrated MySQL using SQLAlchemy.
- Implemented JWT authentication and role-based authorization.
- Developed event management, ticket booking, and cancellation functionality.
- Implemented transactional booking logic to prevent overselling.
- Tested and debugged application workflows.

### Reflection

AI tools were used to accelerate development, explore implementation approaches, and debug issues. The generated suggestions were reviewed, integrated, and tested as part of the development process. The final implementation and its behavior were verified through application testing.

Complete AI conversation history used during the assessment is provided separately in the `prompts/` directory, as required by the assessment instructions.

## Author

**Hardik Gupta**

GitHub: https://github.com/hardikgupta1910

---

**Note:** This project was developed as part of the Event Ticket Booking System TDD assessment.
