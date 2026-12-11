from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from events.models import Event


@pytest.fixture
def upcoming_event(db):
    return Event.objects.create(
        event_code="BOOK-100",
        name="Rock Arena Live",
        venue="National Stadium",
        category="concert",
        date_time=timezone.now() + timedelta(days=5),
        ticket_price=Decimal("500.00"),
        seats_available=10,
    )


@pytest.fixture
def past_event(db):
    return Event.objects.create(
        event_code="PAST-100",
        name="Yesterday Show",
        venue="Old Hall",
        category="theatre",
        date_time=timezone.now() - timedelta(hours=2),
        ticket_price=Decimal("300.00"),
        seats_available=20,
    )


@pytest.fixture
def second_user_client(user_factory):
    user = user_factory(
        username="bob",
        email="bob@example.com",
        password="BobPassword123!",
    )
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client


@pytest.mark.django_db
class TestBookTickets:
    def test_book_requires_authentication(self, api_client, upcoming_event):
        res = api_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 2}, format="json"
        )
        assert res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_book_valid_tickets_creates_confirmed_booking_and_decrements_seats(
        self, auth_client, regular_user, upcoming_event
    ):
        res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 3}, format="json"
        )

        assert res.status_code == status.HTTP_201_CREATED
        assert res.data["user"] == regular_user.id
        assert res.data["event"]["id"] == upcoming_event.id
        assert res.data["tickets"] == 3
        assert Decimal(str(res.data["total_price"])) == Decimal("1500.00")
        assert res.data["status"] == "confirmed"
        assert "booked_at" in res.data

        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 7

    def test_booking_preserves_ticket_price_at_time_of_booking(
        self, auth_client, admin_client, upcoming_event
    ):
        book_res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 2}, format="json"
        )
        assert book_res.status_code == status.HTTP_201_CREATED

        # Admin raises price later
        update_res = admin_client.put(
            f"/api/events/{upcoming_event.id}",
            {
                "event_code": upcoming_event.event_code,
                "name": upcoming_event.name,
                "venue": upcoming_event.venue,
                "category": upcoming_event.category,
                "date_time": upcoming_event.date_time.isoformat(),
                "ticket_price": "999.00",
                "seats_available": 8,
            },
            format="json",
        )
        assert update_res.status_code == status.HTTP_200_OK

        me_res = auth_client.get("/api/bookings/me")
        assert me_res.status_code == status.HTTP_200_OK
        assert Decimal(str(me_res.data[0]["total_price"])) == Decimal("1000.00")

    @pytest.mark.parametrize("invalid_tickets", [0, -1, 1.5, True, "abc", None])
    def test_book_rejects_invalid_ticket_counts_without_changing_seats(
        self, auth_client, upcoming_event, invalid_tickets
    ):
        payload = {} if invalid_tickets is None else {"tickets": invalid_tickets}
        res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", payload, format="json"
        )

        assert res.status_code == status.HTTP_400_BAD_REQUEST
        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 10

    def test_book_rejects_more_tickets_than_available(self, auth_client, upcoming_event):
        res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 11}, format="json"
        )

        assert res.status_code == status.HTTP_400_BAD_REQUEST
        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 10

    def test_book_rejects_past_event(self, auth_client, past_event):
        res = auth_client.post(
            f"/api/events/{past_event.id}/book", {"tickets": 2}, format="json"
        )

        assert res.status_code == status.HTTP_400_BAD_REQUEST
        past_event.refresh_from_db()
        assert past_event.seats_available == 20


@pytest.mark.django_db
class TestAddSeats:
    def test_add_seats_requires_admin(self, api_client, auth_client, upcoming_event):
        assert (
            api_client.post(
                f"/api/events/{upcoming_event.id}/add-seats",
                {"seats": 10},
                format="json",
            ).status_code
            == status.HTTP_401_UNAUTHORIZED
        )
        assert (
            auth_client.post(
                f"/api/events/{upcoming_event.id}/add-seats",
                {"seats": 10},
                format="json",
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_add_seats(self, admin_client, upcoming_event):
        res = admin_client.post(
            f"/api/events/{upcoming_event.id}/add-seats",
            {"seats": 50},
            format="json",
        )

        assert res.status_code == status.HTTP_200_OK
        assert res.data["seats_available"] == 60
        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 60

    @pytest.mark.parametrize("invalid_seats", [0, -5, 2.5, True, "ten"])
    def test_add_seats_rejects_invalid_values(
        self, admin_client, upcoming_event, invalid_seats
    ):
        res = admin_client.post(
            f"/api/events/{upcoming_event.id}/add-seats",
            {"seats": invalid_seats},
            format="json",
        )

        assert res.status_code == status.HTTP_400_BAD_REQUEST
        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 10


@pytest.mark.django_db
class TestMyBookingsAndCancellation:
    def test_my_bookings_only_returns_logged_in_users_bookings(
        self, auth_client, second_user_client, upcoming_event
    ):
        r1 = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 2}, format="json"
        )
        r2 = second_user_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 1}, format="json"
        )
        assert r1.status_code == status.HTTP_201_CREATED
        assert r2.status_code == status.HTTP_201_CREATED

        alice_bookings = auth_client.get("/api/bookings/me")
        assert alice_bookings.status_code == status.HTTP_200_OK
        assert len(alice_bookings.data) == 1
        assert alice_bookings.data[0]["id"] == r1.data["id"]

    def test_owner_can_cancel_confirmed_booking_before_event_starts(
        self, auth_client, upcoming_event
    ):
        book_res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 4}, format="json"
        )
        booking_id = book_res.data["id"]

        cancel_res = auth_client.post(f"/api/bookings/{booking_id}/cancel")
        assert cancel_res.status_code == status.HTTP_200_OK
        assert cancel_res.data["status"] == "cancelled"

        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 10

    def test_booking_cannot_be_cancelled_twice(self, auth_client, upcoming_event):
        book_res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 3}, format="json"
        )
        booking_id = book_res.data["id"]

        first_cancel = auth_client.post(f"/api/bookings/{booking_id}/cancel")
        assert first_cancel.status_code == status.HTTP_200_OK

        second_cancel = auth_client.post(f"/api/bookings/{booking_id}/cancel")
        assert second_cancel.status_code == status.HTTP_400_BAD_REQUEST

        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 10

    def test_other_user_or_admin_cannot_cancel_another_users_booking(
        self, auth_client, second_user_client, admin_client, upcoming_event
    ):
        book_res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 2}, format="json"
        )
        booking_id = book_res.data["id"]

        assert (
            second_user_client.post(f"/api/bookings/{booking_id}/cancel").status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            admin_client.post(f"/api/bookings/{booking_id}/cancel").status_code
            == status.HTTP_403_FORBIDDEN
        )

        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 8

    def test_cannot_cancel_booking_after_event_has_started(
        self, auth_client, upcoming_event
    ):
        book_res = auth_client.post(
            f"/api/events/{upcoming_event.id}/book", {"tickets": 2}, format="json"
        )
        booking_id = book_res.data["id"]

        # Simulate time passing so event has started
        upcoming_event.date_time = timezone.now() - timedelta(minutes=5)
        upcoming_event.save(update_fields=["date_time"])

        cancel_res = auth_client.post(f"/api/bookings/{booking_id}/cancel")
        assert cancel_res.status_code == status.HTTP_400_BAD_REQUEST

        upcoming_event.refresh_from_db()
        assert upcoming_event.seats_available == 8
