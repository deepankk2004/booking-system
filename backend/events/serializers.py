from rest_framework import serializers

from events.models import Event


class EventSerializer(serializers.ModelSerializer):
    """Serializer for Event creation, update, and public listing."""

    is_upcoming = serializers.BooleanField(read_only=True)
    is_sold_out = serializers.BooleanField(read_only=True)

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
            "seats_available",
            "is_upcoming",
            "is_sold_out",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_upcoming", "is_sold_out", "created_at", "updated_at")

    def validate_event_code(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Event code cannot be blank.")

        qs = Event.objects.filter(event_code__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "An event with this event code already exists."
            )
        return cleaned
