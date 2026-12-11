from datetime import datetime, time, timezone as dt_timezone
from decimal import Decimal, InvalidOperation

from django.db.models import Q, QuerySet
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from rest_framework.exceptions import ValidationError


def _parse_decimal(raw_value: str, field_name: str) -> Decimal:
    try:
        return Decimal(raw_value)
    except (InvalidOperation, TypeError):
        raise ValidationError({field_name: f"Invalid decimal value for '{field_name}'."})


def _parse_bound_datetime(raw_value: str, field_name: str, end_of_day: bool) -> datetime:
    parsed_dt = parse_datetime(raw_value)
    if parsed_dt is not None:
        if timezone.is_naive(parsed_dt):
            return timezone.make_aware(parsed_dt, dt_timezone.utc)
        return parsed_dt

    parsed_date = parse_date(raw_value)
    if parsed_date is not None:
        boundary_time = time.max if end_of_day else time.min
        combined = datetime.combine(parsed_date, boundary_time)
        return timezone.make_aware(combined, dt_timezone.utc)

    raise ValidationError(
        {field_name: f"Invalid date or datetime format for '{field_name}'."}
    )


def filter_events(queryset: QuerySet, params) -> QuerySet:
    """Apply search filters (name, venue, category, date range, price range) to Event queryset."""
    q = params.get("q")
    if q:
        queryset = queryset.filter(
            Q(name__icontains=q)
            | Q(venue__icontains=q)
            | Q(event_code__icontains=q)
        )

    name = params.get("name")
    if name:
        queryset = queryset.filter(name__icontains=name)

    venue = params.get("venue")
    if venue:
        queryset = queryset.filter(venue__icontains=venue)

    category = params.get("category")
    if category:
        queryset = queryset.filter(category__iexact=category)

    date_from = params.get("date_from") or params.get("start_date")
    if date_from:
        queryset = queryset.filter(
            date_time__gte=_parse_bound_datetime(date_from, "date_from", end_of_day=False)
        )

    date_to = params.get("date_to") or params.get("end_date")
    if date_to:
        queryset = queryset.filter(
            date_time__lte=_parse_bound_datetime(date_to, "date_to", end_of_day=True)
        )

    min_price = params.get("min_price")
    if min_price not in (None, ""):
        queryset = queryset.filter(ticket_price__gte=_parse_decimal(min_price, "min_price"))

    max_price = params.get("max_price")
    if max_price not in (None, ""):
        queryset = queryset.filter(ticket_price__lte=_parse_decimal(max_price, "max_price"))

    return queryset
