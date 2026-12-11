from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from bookings.models import Booking
from bookings.serializers import BookingSerializer
from bookings.services import add_event_seats, book_tickets, cancel_booking
from events.permissions import IsAdminUser
from events.serializers import EventSerializer


class BookEventView(APIView):
    """POST /api/events/:id/book - Book tickets for an upcoming event."""

    permission_classes = [IsAuthenticated]

    def post(self, request, pk: int):
        booking = book_tickets(
            user=request.user,
            event_id=pk,
            raw_tickets=request.data.get("tickets"),
        )
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class AddEventSeatsView(APIView):
    """POST /api/events/:id/add-seats - Add seats to an event (Admin only)."""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk: int):
        event = add_event_seats(
            event_id=pk,
            raw_seats=request.data.get("seats"),
        )
        return Response(EventSerializer(event).data, status=status.HTTP_200_OK)


class MyBookingsListView(generics.ListAPIView):
    """GET /api/bookings/me - List bookings made by the logged-in user."""

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Booking.objects.filter(user=self.request.user)
            .select_related("event")
            .order_by("-booked_at", "-id")
        )


class CancelBookingView(APIView):
    """POST /api/bookings/:id/cancel - Cancel a booking owned by the logged-in user."""

    permission_classes = [IsAuthenticated]

    def post(self, request, pk: int):
        booking = cancel_booking(user=request.user, booking_id=pk)
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)
