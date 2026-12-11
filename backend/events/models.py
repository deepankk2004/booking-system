from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class EventCategory(models.TextChoices):
    CONCERT = "concert", "Concert"
    CONFERENCE = "conference", "Conference"
    SPORTS = "sports", "Sports"
    THEATRE = "theatre", "Theatre"
    OTHER = "other", "Other"


class Event(models.Model):
    """Represents a bookable event with seating inventory and pricing."""

    event_code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    venue = models.CharField(max_length=255)
    category = models.CharField(max_length=32, choices=EventCategory.choices)
    date_time = models.DateTimeField(db_index=True)
    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    seats_available = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date_time", "id"]

    def __str__(self) -> str:
        return f"{self.event_code} - {self.name}"

    @property
    def is_upcoming(self) -> bool:
        return self.date_time > timezone.now()

    @property
    def is_sold_out(self) -> bool:
        return self.seats_available == 0
