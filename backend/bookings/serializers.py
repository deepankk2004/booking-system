from rest_framework import serializers

from bookings.models import Booking
from events.models import Event


class BookingEventSummarySerializer(serializers.ModelSerializer):
    """Lightweight event snapshot embedded in booking responses."""

    class Meta:
        model = Event
        fields = (
            "id",
            "event_code",
            "name",
            "venue",
            "category",
            "date_time",
            "ticket_price",
        )
        read_only_fields = fields


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for booking records returned to users."""

    event = BookingEventSummarySerializer(read_only=True)
    can_cancel = serializers.BooleanField(read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id",
            "user",
            "event",
            "tickets",
            "total_price",
            "booked_at",
            "status",
            "can_cancel",
        )
        read_only_fields = fields
