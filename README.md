# EventHub – Event Ticket Booking System

## Project Overview

EventHub is a web-based event ticket booking system developed using Django REST Framework and HTML, CSS, and JavaScript.

Users can register, log in, browse upcoming events, search for events, book tickets, view their bookings, and cancel bookings. Administrators can manage events and available seats.

## Features

### User Features
- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- Search and filter events by name, venue, category, price, and date.
- Book tickets for available events.
- View personal booking history.
- Cancel bookings before the event starts.
- Automatic seat restoration after cancellation.

### Admin Features
- Admin-only event creation.
- Update event details.
- Delete events.
- Add available seats.
- Manage event information.

### Booking Features
- Prevent booking past events.
- Validate ticket quantity.
- Prevent booking more tickets than available seats.
- Automatically calculate total ticket price.
- Prevent duplicate cancellation.
- Ensure only the booking owner can cancel their booking.

## Technologies Used

**Backend**
- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT

**Frontend**
- HTML
- CSS
- JavaScript

**Database**
- SQLite

**Testing and Version Control**
- Django REST Framework APITestCase
- Git
- GitHub

## Project Structure

```text
TicketBookingSystem/
│
├── accounts/
│   ├── migrations/
│   ├── tests.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── events/
│   ├── migrations/
│   ├── tests.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── TicketBookingSystem/
│   ├── settings.py
│   └── urls.py
│
├── frontend/
│   ├── css/
│   ├── js/
│   ├── index.html
│   ├── register.html
│   ├── dashboard.html
│   ├── events.html
│   ├── bookings.html
│   └── admin.html
│
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/EventHub-Ticket-Booking-System.git
cd EventHub-Ticket-Booking-System
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate it on Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 6. Start the Django Development Server

```bash
python manage.py runserver
```

Backend runs at:

`http://127.0.0.1:8000/`

### 7. Run the Frontend

Open the `frontend` folder using VS Code Live Server.

Frontend runs at:

`http://127.0.0.1:5500/frontend/index.html`

## API Endpoints

Base URL: `http://127.0.0.1:8000/api/`

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register/` | Register a new user |
| POST | `/auth/login/` | Obtain JWT tokens |
| POST | `/auth/token/refresh/` | Refresh access token |
| GET | `/auth/me/` | Get current user details |

### Events

| Method | Endpoint | Description |
|---|---|---|
| GET | `/events/` | List upcoming events |
| POST | `/events/` | Create an event (Admin) |
| GET | `/events/search/` | Search and filter events |
| PUT | `/events/{id}/` | Update an event (Admin) |
| DELETE | `/events/{id}/delete/` | Delete an event (Admin) |
| POST | `/events/{id}/add-seats/` | Add available seats (Admin) |

### Bookings

| Method | Endpoint | Description |
|---|---|---|
| POST | `/events/{id}/book/` | Book event tickets |
| GET | `/events/bookings/me/` | View my bookings |
| POST | `/events/bookings/{id}/cancel/` | Cancel my booking |

## Running Automated Tests

Run the event tests:

```bash
python manage.py test events
```

Run the account tests:

```bash
python manage.py test accounts
```

Run all tests:

```bash
python manage.py test
```

## Authentication and Authorization

The project uses JSON Web Token (JWT) authentication.

- Users must authenticate to access protected APIs.
- Only administrators (`is_staff=True`) can create, update, and delete events or add seats.
- Users can access and manage only their own bookings.

## Database

SQLite is used as the development database. Django ORM manages database operations and relationships between users, events, and bookings.

## Author

Developed as an Event Ticket Booking System project.
