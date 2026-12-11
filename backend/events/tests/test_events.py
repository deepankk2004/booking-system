from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status


def _future_iso(days=7, hours=0):
    return (timezone.now() + timedelta(days=days, hours=hours)).isoformat()


def _past_iso(days=2):
    return (timezone.now() - timedelta(days=days)).isoformat()


def _event_payload(
    event_code="CONF-2026",
    name="Django Summit 2026",
    venue="Bengaluru Convention Center",
    category="conference",
    date_time=None,
    ticket_price="1499.00",
    seats_available=100,
):
    return {
        "event_code": event_code,
        "name": name,
        "venue": venue,
        "category": category,
        "date_time": date_time or _future_iso(days=10),
        "ticket_price": ticket_price,
        "seats_available": seats_available,
    }


@pytest.mark.django_db
class TestEventPermissionsAndCrud:
    EVENTS_URL = "/api/events"

    def test_unauthenticated_requests_return_401(self, api_client):
        assert api_client.get(self.EVENTS_URL).status_code == status.HTTP_401_UNAUTHORIZED
        assert (
            api_client.post(self.EVENTS_URL, _event_payload(), format="json").status_code
            == status.HTTP_401_UNAUTHORIZED
        )
        assert (
            api_client.get(f"{self.EVENTS_URL}/search").status_code
            == status.HTTP_401_UNAUTHORIZED
        )
        assert (
            api_client.put(f"{self.EVENTS_URL}/1", {}, format="json").status_code
            == status.HTTP_401_UNAUTHORIZED
        )
        assert (
            api_client.delete(f"{self.EVENTS_URL}/1").status_code
            == status.HTTP_401_UNAUTHORIZED
        )

    def test_regular_user_cannot_create_update_or_delete_event(
        self, auth_client, admin_client
    ):
        created = admin_client.post(self.EVENTS_URL, _event_payload(), format="json")
        assert created.status_code == status.HTTP_201_CREATED
        event_id = created.data["id"]

        assert (
            auth_client.post(
                self.EVENTS_URL, _event_payload(event_code="NEW-1"), format="json"
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            auth_client.put(
                f"{self.EVENTS_URL}/{event_id}",
                _event_payload(name="Hijacked"),
                format="json",
            ).status_code
            == status.HTTP_403_FORBIDDEN
        )
        assert (
            auth_client.delete(f"{self.EVENTS_URL}/{event_id}").status_code
            == status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_create_event_with_valid_payload(self, admin_client):
        response = admin_client.post(
            self.EVENTS_URL, _event_payload(), format="json"
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["event_code"] == "CONF-2026"
        assert response.data["name"] == "Django Summit 2026"
        assert response.data["venue"] == "Bengaluru Convention Center"
        assert response.data["category"] == "conference"
        assert Decimal(str(response.data["ticket_price"])) == Decimal("1499.00")
        assert response.data["seats_available"] == 100
        assert "id" in response.data

    def test_create_event_rejects_duplicate_event_code(self, admin_client):
        first = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="ROCK-01"), format="json"
        )
        assert first.status_code == status.HTTP_201_CREATED

        dup_exact = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="ROCK-01"), format="json"
        )
        dup_case = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="rock-01"), format="json"
        )

        assert dup_exact.status_code == status.HTTP_400_BAD_REQUEST
        assert dup_case.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_event_rejects_negative_price_seats_or_invalid_category(
        self, admin_client
    ):
        bad_price = admin_client.post(
            self.EVENTS_URL,
            _event_payload(event_code="BAD-1", ticket_price="-10.00"),
            format="json",
        )
        bad_seats = admin_client.post(
            self.EVENTS_URL,
            _event_payload(event_code="BAD-2", seats_available=-5),
            format="json",
        )
        bad_cat = admin_client.post(
            self.EVENTS_URL,
            _event_payload(event_code="BAD-3", category="invalid_cat"),
            format="json",
        )

        assert bad_price.status_code == status.HTTP_400_BAD_REQUEST
        assert bad_seats.status_code == status.HTTP_400_BAD_REQUEST
        assert bad_cat.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_upcoming_events_excludes_past_events_and_orders_by_date(
        self, admin_client, auth_client
    ):
        later = admin_client.post(
            self.EVENTS_URL,
            _event_payload(
                event_code="LATER-1", name="Later Event", date_time=_future_iso(days=20)
            ),
            format="json",
        )
        sooner = admin_client.post(
            self.EVENTS_URL,
            _event_payload(
                event_code="SOON-1", name="Sooner Event", date_time=_future_iso(days=3)
            ),
            format="json",
        )
        past = admin_client.post(
            self.EVENTS_URL,
            _event_payload(
                event_code="PAST-1", name="Past Event", date_time=_past_iso(days=2)
            ),
            format="json",
        )
        assert later.status_code == status.HTTP_201_CREATED
        assert sooner.status_code == status.HTTP_201_CREATED
        assert past.status_code == status.HTTP_201_CREATED

        response = auth_client.get(self.EVENTS_URL)
        assert response.status_code == status.HTTP_200_OK
        codes = [item["event_code"] for item in response.data]
        assert codes == ["SOON-1", "LATER-1"]

    def test_admin_can_update_event_and_rejects_conflicting_event_code(
        self, admin_client
    ):
        e1 = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="EVT-1"), format="json"
        ).data
        e2 = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="EVT-2"), format="json"
        ).data

        # Keeping own event_code succeeds
        updated = admin_client.put(
            f"{self.EVENTS_URL}/{e1['id']}",
            _event_payload(event_code="EVT-1", name="Updated Summit", seats_available=250),
            format="json",
        )
        assert updated.status_code == status.HTTP_200_OK
        assert updated.data["name"] == "Updated Summit"
        assert updated.data["seats_available"] == 250

        # Changing to EVT-2 fails
        conflict = admin_client.put(
            f"{self.EVENTS_URL}/{e1['id']}",
            _event_payload(event_code=e2["event_code"]),
            format="json",
        )
        assert conflict.status_code == status.HTTP_400_BAD_REQUEST

    def test_admin_can_delete_event(self, admin_client, auth_client):
        created = admin_client.post(
            self.EVENTS_URL, _event_payload(event_code="DEL-1"), format="json"
        ).data

        delete_res = admin_client.delete(f"{self.EVENTS_URL}/{created['id']}")
        assert delete_res.status_code == status.HTTP_204_NO_CONTENT

        list_res = auth_client.get(self.EVENTS_URL)
        assert all(item["id"] != created["id"] for item in list_res.data)


@pytest.mark.django_db
class TestEventSearch:
    EVENTS_URL = "/api/events"
    SEARCH_URL = "/api/events/search"

    @pytest.fixture(autouse=True)
    def seed_events(self, admin_client):
        now = timezone.now()
        samples = [
            _event_payload(
                event_code="CON-1",
                name="Coldplay World Tour",
                venue="DY Patil Stadium, Mumbai",
                category="concert",
                date_time=(now + timedelta(days=5)).isoformat(),
                ticket_price="4500.00",
                seats_available=500,
            ),
            _event_payload(
                event_code="TEC-1",
                name="PyCon India",
                venue="NIMHANS Convention, Bengaluru",
                category="conference",
                date_time=(now + timedelta(days=15)).isoformat(),
                ticket_price="1200.00",
                seats_available=200,
            ),
            _event_payload(
                event_code="SPT-1",
                name="IPL Finale",
                venue="Chinnaswamy Stadium, Bengaluru",
                category="sports",
                date_time=(now + timedelta(days=25)).isoformat(),
                ticket_price="2500.00",
                seats_available=300,
            ),
            _event_payload(
                event_code="THT-1",
                name="Hamlet Live",
                venue="Prithvi Theatre, Mumbai",
                category="theatre",
                date_time=(now + timedelta(days=35)).isoformat(),
                ticket_price="800.00",
                seats_available=80,
            ),
        ]
        for payload in samples:
            res = admin_client.post(self.EVENTS_URL, payload, format="json")
            assert res.status_code == status.HTTP_201_CREATED

    def test_search_by_name_venue_and_category(self, auth_client):
        by_name = auth_client.get(self.SEARCH_URL, {"name": "coldplay"})
        assert by_name.status_code == status.HTTP_200_OK
        assert [e["event_code"] for e in by_name.data] == ["CON-1"]

        by_venue = auth_client.get(self.SEARCH_URL, {"venue": "bengaluru"})
        assert by_venue.status_code == status.HTTP_200_OK
        assert [e["event_code"] for e in by_venue.data] == ["TEC-1", "SPT-1"]

        by_category = auth_client.get(self.SEARCH_URL, {"category": "theatre"})
        assert by_category.status_code == status.HTTP_200_OK
        assert [e["event_code"] for e in by_category.data] == ["THT-1"]

    def test_search_by_price_range(self, auth_client):
        res = auth_client.get(
            self.SEARCH_URL, {"min_price": "1000", "max_price": "3000"}
        )
        assert res.status_code == status.HTTP_200_OK
        assert [e["event_code"] for e in res.data] == ["TEC-1", "SPT-1"]

    def test_search_by_date_range(self, auth_client):
        now = timezone.now()
        date_from = (now + timedelta(days=10)).date().isoformat()
        date_to = (now + timedelta(days=30)).date().isoformat()

        res = auth_client.get(
            self.SEARCH_URL, {"date_from": date_from, "date_to": date_to}
        )
        assert res.status_code == status.HTTP_200_OK
        assert [e["event_code"] for e in res.data] == ["TEC-1", "SPT-1"]

    def test_search_rejects_invalid_numeric_or_date_filters(self, auth_client):
        bad_price = auth_client.get(self.SEARCH_URL, {"min_price": "abc"})
        bad_date = auth_client.get(self.SEARCH_URL, {"date_from": "not-a-date"})

        assert bad_price.status_code == status.HTTP_400_BAD_REQUEST
        assert bad_date.status_code == status.HTTP_400_BAD_REQUEST
