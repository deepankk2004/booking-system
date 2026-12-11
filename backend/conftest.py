import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture
def api_client():
    """Return an unauthenticated DRF APIClient."""
    return APIClient()


@pytest.fixture
def user_factory(db):
    """Factory fixture to create standard or admin users."""

    def create_user(
        username="user1",
        email="user1@example.com",
        password="StrongPassword123!",
        is_staff=False,
        is_superuser=False,
        first_name="Test",
        last_name="User",
    ):
        return User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_staff=is_staff,
            is_superuser=is_superuser,
            first_name=first_name,
            last_name=last_name,
        )

    return create_user


@pytest.fixture
def regular_user(user_factory):
    """Return a standard non-admin user."""
    return user_factory(
        username="alice",
        email="alice@example.com",
        password="AlicePassword123!",
        first_name="Alice",
        last_name="Smith",
    )


@pytest.fixture
def admin_user(user_factory):
    """Return an admin user."""
    return user_factory(
        username="admin",
        email="admin@example.com",
        password="AdminPassword123!",
        is_staff=True,
        first_name="Admin",
        last_name="User",
    )


@pytest.fixture
def auth_client(regular_user):
    """Return an APIClient authenticated as a regular user."""
    client = APIClient()
    refresh = RefreshToken.for_user(regular_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client


@pytest.fixture
def admin_client(admin_user):
    """Return an APIClient authenticated as an admin user."""
    client = APIClient()
    refresh = RefreshToken.for_user(admin_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client
