from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from bookings.models import Booking, BookingStatus
from events.models import Event


def parse_positive_whole_number(raw_value, field_name: str) -> int:
    """Validate that a JSON value is a whole integer >= 1 (rejects bools, floats, strings)."""
    if isinstance(raw_value, bool) or not isinstance(raw_value, int) or raw_value < 1:
        raise ValidationError(
            {field_name: f"'{field_name}' must be a whole number of at least 1."}
        )
    return raw_value


def _get_locked_event(event_id: int) -> Event:
    """Fetch and row-lock an Event inside an active transaction."""
    event = Event.objects.select_for_update().filter(pk=event_id).first()
    if event is None:
        raise NotFound("Event not found.")
    return event


def book_tickets(*, user, event_id: int, raw_tickets) -> Booking:
    """Atomically reserve tickets for an upcoming event and snapshot the total price."""
    tickets = parse_positive_whole_number(raw_tickets, "tickets")

    with transaction.atomic():
        event = _get_locked_event(event_id)

        if event.date_time <= timezone.now():
            raise ValidationError(
                {"detail": "Cannot book tickets for an event that has already started or passed."}
            )

        if tickets > event.seats_available:
            raise ValidationError(
                {"tickets": f"Only {event.seats_available} seats are available for this event."}
            )

        event.seats_available -= tickets
        event.save(update_fields=["seats_available", "updated_at"])

        total_price = (event.ticket_price * Decimal(tickets)).quantize(Decimal("0.01"))
        return Booking.objects.create(
            user=user,
            event=event,
            tickets=tickets,
            total_price=total_price,
            status=BookingStatus.CONFIRMED,
        )


def add_event_seats(*, event_id: int, raw_seats) -> Event:
    """Atomically add available seats to an event."""
    seats = parse_positive_whole_number(raw_seats, "seats")

    with transaction.atomic():
        event = _get_locked_event(event_id)
        event.seats_available += seats
        event.save(update_fields=["seats_available", "updated_at"])
        return event


def cancel_booking(*, user, booking_id: int) -> Booking:
    """Atomically cancel a confirmed booking owned by the user before the event starts."""
    with transaction.atomic():
        booking = (
            Booking.objects.select_for_update()
            .select_related("event")
            .filter(pk=booking_id)
            .first()
        )
        if booking is None:
            raise NotFound("Booking not found.")

        if booking.user_id != user.id:
            raise PermissionDenied("Only the user who made this booking can cancel it.")

        if booking.status == BookingStatus.CANCELLED:
            raise ValidationError({"detail": "This booking has already been cancelled."})

        event = Event.objects.select_for_update().get(pk=booking.event_id)
        if event.date_time <= timezone.now():
            raise ValidationError(
                {"detail": "Cannot cancel a booking after the event has already started."}
            )

        booking.status = BookingStatus.CANCELLED
        booking.save(update_fields=["status"])

        event.seats_available += booking.tickets
        event.save(update_fields=["seats_available", "updated_at"])
        booking.event = event
        return booking
