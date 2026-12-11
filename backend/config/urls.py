"""Root URL configuration for Event Ticket Booking System."""
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("events.urls")),
    path("api/", include("bookings.urls")),
    re_path(r"^(?:.*)/?$", TemplateView.as_view(template_name="index.html")),
]
