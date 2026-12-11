from django.urls import re_path

from bookings.views import (
    AddEventSeatsView,
    BookEventView,
    CancelBookingView,
    MyBookingsListView,
)

urlpatterns = [
    re_path(r"^events/(?P<pk>\d+)/book/?$", BookEventView.as_view(), name="event-book"),
    re_path(
        r"^events/(?P<pk>\d+)/add-seats/?$",
        AddEventSeatsView.as_view(),
        name="event-add-seats",
    ),
    re_path(r"^bookings/me/?$", MyBookingsListView.as_view(), name="bookings-me"),
    re_path(
        r"^bookings/(?P<pk>\d+)/cancel/?$",
        CancelBookingView.as_view(),
        name="booking-cancel",
    ),
]
