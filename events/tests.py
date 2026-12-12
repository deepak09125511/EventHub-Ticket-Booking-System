from django.test import TestCase

# Create your tests here.


from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from .models import Event, Booking

User = get_user_model()


class EventBookingTests(APITestCase):

    def setUp(self):
        # Create a normal user
        self.user = User.objects.create_user(
            username="testuser",
            password="TestPass123!"
        )

        # Create an administrator
        self.admin = User.objects.create_user(
            username="adminuser",
            password="AdminPass123!",
            is_staff=True
        )

        # Create a future event
        self.event = Event.objects.create(
            event_code="EVT001",
            name="Music Concert",
            venue="Kozhikode",
            category="concert",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=100
        )

        self.client = APIClient()

    def authenticate_user(self):
        self.client.force_authenticate(user=self.user)

    def authenticate_admin(self):
        self.client.force_authenticate(user=self.admin)

    # ---------------- EVENT TESTS ----------------

    def test_user_can_view_upcoming_events(self):
        self.authenticate_user()

        response = self.client.get("/api/events/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_create_event(self):
        self.authenticate_admin()

        data = {
            "event_code": "EVT002",
            "name": "Tech Conference",
            "venue": "Kochi",
            "category": "conference",
            "date_time": (
                timezone.now() + timedelta(days=20)
            ).isoformat(),
            "ticket_price": "750.00",
            "available_seats": 200
        }

        response = self.client.post(
            "/api/events/",
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Event.objects.filter(event_code="EVT002").exists()
        )

    def test_normal_user_cannot_create_event(self):
        self.authenticate_user()

        data = {
            "event_code": "EVT003",
            "name": "Unauthorized Event",
            "venue": "Kochi",
            "category": "concert",
            "date_time": (
                timezone.now() + timedelta(days=20)
            ).isoformat(),
            "ticket_price": "500.00",
            "available_seats": 50
        }

        response = self.client.post(
            "/api/events/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_update_event(self):
        self.authenticate_admin()

        data = {
            "event_code": self.event.event_code,
            "name": "Updated Concert",
            "venue": self.event.venue,
            "category": self.event.category,
            "date_time": self.event.date_time.isoformat(),
            "ticket_price": "600.00",
            "available_seats": 100
        }

        response = self.client.put(
            f"/api/events/{self.event.id}/",
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.event.refresh_from_db()
        self.assertEqual(self.event.name, "Updated Concert")

    def test_admin_can_delete_event(self):
        self.authenticate_admin()

        response = self.client.delete(
            f"/api/events/{self.event.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )
        self.assertFalse(
            Event.objects.filter(id=self.event.id).exists()
        )

    def test_normal_user_cannot_update_event(self):
        self.authenticate_user()

        response = self.client.put(
            f"/api/events/{self.event.id}/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # ---------------- BOOKING TESTS ----------------

    def test_user_can_book_tickets(self):
        self.authenticate_user()

        response = self.client.post(
            f"/api/events/{self.event.id}/book/",
            {"ticket_count": 2},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 98)

        booking = Booking.objects.get(user=self.user)
        self.assertEqual(booking.ticket_count, 2)
        self.assertEqual(booking.total_price, Decimal("1000.00"))

    def test_booking_rejected_when_seats_are_insufficient(self):
        self.authenticate_user()

        response = self.client.post(
            f"/api/events/{self.event.id}/book/",
            {"ticket_count": 101},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_rejected_for_zero_tickets(self):
        self.authenticate_user()

        response = self.client.post(
            f"/api/events/{self.event.id}/book/",
            {"ticket_count": 0},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_booking_rejected_for_past_event(self):
        self.authenticate_user()

        past_event = Event.objects.create(
            event_code="EVT004",
            name="Past Event",
            venue="Kozhikode",
            category="concert",
            date_time=timezone.now() - timedelta(days=1),
            ticket_price=Decimal("300.00"),
            available_seats=50
        )

        response = self.client.post(
            f"/api/events/{past_event.id}/book/",
            {"ticket_count": 1},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_user_can_view_own_bookings(self):
        self.authenticate_user()

        Booking.objects.create(
            user=self.user,
            event=self.event,
            ticket_count=2,
            total_price=Decimal("1000.00")
        )

        response = self.client.get(
            "/api/events/bookings/me/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # ---------------- CANCELLATION TESTS ----------------

    def test_user_can_cancel_own_booking(self):
        self.authenticate_user()

        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            ticket_count=2,
            total_price=Decimal("1000.00")
        )

        self.event.available_seats = 98
        self.event.save()

        response = self.client.post(
            f"/api/events/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.event.refresh_from_db()
        booking.refresh_from_db()

        self.assertEqual(self.event.available_seats, 100)
        self.assertEqual(booking.status, "cancelled")

    def test_user_cannot_cancel_another_users_booking(self):
        self.authenticate_user()

        another_user = User.objects.create_user(
            username="anotheruser",
            password="TestPass123!"
        )

        booking = Booking.objects.create(
            user=another_user,
            event=self.event,
            ticket_count=2,
            total_price=Decimal("1000.00")
        )

        response = self.client.post(
            f"/api/events/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_booking_cannot_be_cancelled_twice(self):
        self.authenticate_user()

        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            ticket_count=2,
            total_price=Decimal("1000.00"),
            status="cancelled"
        )

        response = self.client.post(
            f"/api/events/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # ---------------- SEAT MANAGEMENT TESTS ----------------

    def test_admin_can_add_seats(self):
        self.authenticate_admin()

        response = self.client.post(
            f"/api/events/{self.event.id}/add-seats/",
            {"seats": 20},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 120)

    def test_normal_user_cannot_add_seats(self):
        self.authenticate_user()

        response = self.client.post(
            f"/api/events/{self.event.id}/add-seats/",
            {"seats": 20},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
