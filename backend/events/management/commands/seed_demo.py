from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Event, EventCategory

User = get_user_model()


class Command(BaseCommand):
    help = "Seed demo admin, standard user, and upcoming events for local evaluation."

    def add_arguments(self, parser):
        parser.add_argument(
            "--events-only",
            action="store_true",
            help="Seed upcoming events without creating demo user accounts.",
        )

    def handle(self, *args, **options):
        if not options["events_only"]:
            admin_user, created_admin = User.objects.get_or_create(
                username="admin",
                defaults={
                    "email": "admin@eventpulse.local",
                    "first_name": "Event",
                    "last_name": "Admin",
                    "is_staff": True,
                    "is_superuser": True,
                },
            )
            if created_admin:
                admin_user.set_password("Admin123!")
                admin_user.save()

            demo_user, created_demo = User.objects.get_or_create(
                username="demo",
                defaults={
                    "email": "demo@eventpulse.local",
                    "first_name": "Demo",
                    "last_name": "Attendee",
                    "is_staff": False,
                },
            )
            if created_demo:
                demo_user.set_password("DemoUser123!")
                demo_user.save()

        now = timezone.now()
        sample_events = [
            {
                "event_code": "CON-2026-01",
                "name": "Arijit Singh Symphony Tour",
                "venue": "Jio World Garden, Mumbai",
                "category": EventCategory.CONCERT,
                "date_time": now + timedelta(days=6, hours=3),
                "ticket_price": Decimal("2499.00"),
                "seats_available": 140,
            },
            {
                "event_code": "TEC-2026-02",
                "name": "PyCon India & Django Day",
                "venue": "NIMHANS Convention Centre, Bengaluru",
                "category": EventCategory.CONFERENCE,
                "date_time": now + timedelta(days=12, hours=1),
                "ticket_price": Decimal("1499.00"),
                "seats_available": 85,
            },
            {
                "event_code": "SPT-2026-03",
                "name": "Bengaluru FC vs Mumbai City FC",
                "venue": "Sree Kanteerava Stadium, Bengaluru",
                "category": EventCategory.SPORTS,
                "date_time": now + timedelta(days=18, hours=4),
                "ticket_price": Decimal("799.00"),
                "seats_available": 320,
            },
            {
                "event_code": "THT-2026-04",
                "name": "Mughal-e-Azam: The Grand Musical",
                "venue": "NCPA Jamshed Bhabha Theatre, Mumbai",
                "category": EventCategory.THEATRE,
                "date_time": now + timedelta(days=24, hours=2),
                "ticket_price": Decimal("1850.00"),
                "seats_available": 42,
            },
            {
                "event_code": "CON-2026-05",
                "name": "Indie Rooftop Jazz Night",
                "venue": "The Courtyard, Hyderabad",
                "category": EventCategory.CONCERT,
                "date_time": now + timedelta(days=30, hours=5),
                "ticket_price": Decimal("950.00"),
                "seats_available": 0,
            },
            {
                "event_code": "TEC-2026-06",
                "name": "Cloud & AI Architecture Summit",
                "venue": "Bharat Mandapam, New Delhi",
                "category": EventCategory.CONFERENCE,
                "date_time": now + timedelta(days=40, hours=0),
                "ticket_price": Decimal("3200.00"),
                "seats_available": 200,
            },
        ]

        created_count = 0
        for item in sample_events:
            _, created = Event.objects.get_or_create(
                event_code=item["event_code"], defaults=item
            )
            if created:
                created_count += 1

        message = f"Seed complete. New events: {created_count}"
        if not options["events_only"]:
            message = (
                "Seed complete. Admin: admin/Admin123! | User: demo/DemoUser123! "
                f"| New events: {created_count}"
            )
        self.stdout.write(self.style.SUCCESS(message))
