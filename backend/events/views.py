from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from events.filters import filter_events
from events.models import Event
from events.permissions import IsAdminOrReadOnly
from events.serializers import EventSerializer


def _base_event_queryset(request):
    include_past = (
        request.query_params.get("include_past", "").lower() == "true"
        and getattr(request.user, "is_admin", False)
    )
    qs = Event.objects.all()
    if not include_past:
        qs = qs.filter(date_time__gt=timezone.now())
    return qs.order_by("date_time", "id")


class EventListCreateView(generics.ListCreateAPIView):
    """GET /api/events (upcoming events) and POST /api/events (Admin only)."""

    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]

    def get_queryset(self):
        return _base_event_queryset(self.request)


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE /api/events/:id (mutations Admin only)."""

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]


class EventSearchView(generics.ListAPIView):
    """GET /api/events/search - Filter upcoming events by name, venue, category, date, or price."""

    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return filter_events(_base_event_queryset(self.request), self.request.query_params)
