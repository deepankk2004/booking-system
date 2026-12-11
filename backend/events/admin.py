from django.contrib import admin

from events.models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("event_code", "name", "category", "venue", "date_time", "ticket_price", "seats_available")
    list_filter = ("category",)
    search_fields = ("event_code", "name", "venue")
