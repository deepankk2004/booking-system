# Test Suite Report

**Date:** 2026-12-11
**Database Engine:** PostgreSQL (`django.db.backends.postgresql`)

## Summary

| Suite | Framework | Passed | Failed | Skipped | Total | Coverage |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Backend API (`accounts`, `events`, `bookings`) | pytest + pytest-django | 45 | 0 | 0 | 45 | 95% |
| Frontend SPA (`src/__tests__/Components.test.jsx`) | Vitest + React Testing Library | 5 | 0 | 0 | 5 | — |
| **Total** | | **50** | **0** | **0** | **50** | |

---

## Backend Test Output (`pytest --cov=accounts --cov=events --cov=bookings --cov-report=term-missing`)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.6, pytest-8.4.2, pluggy-1.7.0 -- C:\Users\HP\Downloads\incubyte_event-ticket-system\backend\.venv\Scripts\python.exe
cachedir: .pytest_cache
django: version: 5.2.20, settings: config.settings (from ini)
rootdir: C:\Users\HP\Downloads\incubyte_event-ticket-system\backend
configfile: pytest.ini
plugins: cov-6.3.0, django-4.14.0
collecting ... collected 45 items

accounts/tests/test_auth.py::TestAuthRegistration::test_register_valid_user_returns_201_and_tokens PASSED [  2%]
accounts/tests/test_auth.py::TestAuthRegistration::test_register_cannot_self_assign_admin_role PASSED [  4%]
accounts/tests/test_auth.py::TestAuthRegistration::test_register_duplicate_username_rejected PASSED [  6%]
accounts/tests/test_auth.py::TestAuthRegistration::test_register_duplicate_email_rejected PASSED [  8%]
accounts/tests/test_auth.py::TestAuthRegistration::test_register_missing_required_fields_rejected PASSED [ 11%]
accounts/tests/test_auth.py::TestAuthLoginAndMe::test_login_with_valid_username_returns_jwt_and_user PASSED [ 13%]
accounts/tests/test_auth.py::TestAuthLoginAndMe::test_login_with_email_returns_jwt_and_user PASSED [ 15%]
accounts/tests/test_auth.py::TestAuthLoginAndMe::test_login_with_invalid_password_returns_401 PASSED [ 17%]
accounts/tests/test_auth.py::TestAuthLoginAndMe::test_me_requires_authentication PASSED [ 20%]
accounts/tests/test_auth.py::TestAuthLoginAndMe::test_me_returns_authenticated_user PASSED [ 22%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_requires_authentication PASSED [ 24%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_valid_tickets_creates_confirmed_booking_and_decrements_seats PASSED [ 26%]
bookings/tests/test_bookings.py::TestBookTickets::test_booking_preserves_ticket_price_at_time_of_booking PASSED [ 28%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[0] PASSED [ 31%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[-1] PASSED [ 33%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[1.5] PASSED [ 35%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[True] PASSED [ 37%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[abc] PASSED [ 40%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_invalid_ticket_counts_without_changing_seats[None] PASSED [ 42%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_more_tickets_than_available PASSED [ 44%]
bookings/tests/test_bookings.py::TestBookTickets::test_book_rejects_past_event PASSED [ 46%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_requires_admin PASSED [ 48%]
bookings/tests/test_bookings.py::TestAddSeats::test_admin_can_add_seats PASSED [ 51%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_rejects_invalid_values[0] PASSED [ 53%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_rejects_invalid_values[-5] PASSED [ 55%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_rejects_invalid_values[2.5] PASSED [ 57%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_rejects_invalid_values[True] PASSED [ 60%]
bookings/tests/test_bookings.py::TestAddSeats::test_add_seats_rejects_invalid_values[ten] PASSED [ 62%]
bookings/tests/test_bookings.py::TestMyBookingsAndCancellation::test_my_bookings_only_returns_logged_in_users_bookings PASSED [ 64%]
bookings/tests/test_bookings.py::TestMyBookingsAndCancellation::test_owner_can_cancel_confirmed_booking_before_event_starts PASSED [ 66%]
bookings/tests/test_bookings.py::TestMyBookingsAndCancellation::test_booking_cannot_be_cancelled_twice PASSED [ 68%]
bookings/tests/test_bookings.py::TestMyBookingsAndCancellation::test_other_user_or_admin_cannot_cancel_another_users_booking PASSED [ 71%]
bookings/tests/test_bookings.py::TestMyBookingsAndCancellation::test_cannot_cancel_booking_after_event_has_started PASSED [ 73%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_unauthenticated_requests_return_401 PASSED [ 75%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_regular_user_cannot_create_update_or_delete_event PASSED [ 77%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_admin_can_create_event_with_valid_payload PASSED [ 80%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_create_event_rejects_duplicate_event_code PASSED [ 82%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_create_event_rejects_negative_price_seats_or_invalid_category PASSED [ 84%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_list_upcoming_events_excludes_past_events_and_orders_by_date PASSED [ 86%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_admin_can_update_event_and_rejects_conflicting_event_code PASSED [ 88%]
events/tests/test_events.py::TestEventPermissionsAndCrud::test_admin_can_delete_event PASSED [ 91%]
events/tests/test_events.py::TestEventSearch::test_search_by_name_venue_and_category PASSED [ 93%]
events/tests/test_events.py::TestEventSearch::test_search_by_price_range PASSED [ 95%]
events/tests/test_events.py::TestEventSearch::test_search_by_date_range PASSED [ 97%]
events/tests/test_events.py::TestEventSearch::test_search_rejects_invalid_numeric_or_date_filters PASSED [100%]

=============================== tests coverage ================================
Name                                      Stmts   Miss  Cover   Missing
-----------------------------------------------------------------------
accounts\models.py                            7      0   100%
accounts\serializers.py                      41      1    98%   38
accounts\urls.py                              3      0   100%
accounts\views.py                            27      0   100%
bookings\models.py                           22      1    95%   40
bookings\serializers.py                      15      0   100%
bookings\services.py                         52      2    96%   24, 79
bookings\urls.py                              3      0   100%
bookings\views.py                            29      0   100%
events\filters.py                            49      5    90%   22, 26-28, 39
events\models.py                             30      1    97%   37
events\permissions.py                        11      1    91%   20
events\serializers.py                        19      1    95%   33
events\urls.py                                3      0   100%
events\views.py                              27      0   100%
-----------------------------------------------------------------------
TOTAL                                       721     38    95%
============================= 45 passed in 52.91s =============================
```

## Frontend Test Output (`npm test`)

```text
 RUN  v2.1.9 C:/Users/HP/Downloads/incubyte_event-ticket-system/frontend

 ✓ src/__tests__/Components.test.jsx (5 tests) 778ms
   ✓ EventCard > enables Book Tickets button for upcoming event with seats 479ms

 Test Files  1 passed (1)
      Tests  5 passed (5)
```
