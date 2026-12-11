import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestAuthRegistration:
    REGISTER_URL = "/api/auth/register"

    def test_register_valid_user_returns_201_and_tokens(self, api_client):
        payload = {
            "username": "deepank",
            "email": "deepank@example.com",
            "password": "SecurePassword123!",
            "first_name": "Deepank",
            "last_name": "Yadav",
        }

        response = api_client.post(self.REGISTER_URL, payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"]["username"] == "deepank"
        assert response.data["user"]["email"] == "deepank@example.com"
        assert response.data["user"]["is_admin"] is False
        assert "password" not in response.data["user"]
        assert User.objects.filter(username="deepank").exists()

    def test_register_cannot_self_assign_admin_role(self, api_client):
        payload = {
            "username": "wannabe_admin",
            "email": "wannabe@example.com",
            "password": "SecurePassword123!",
            "is_staff": True,
            "is_superuser": True,
            "is_admin": True,
        }

        response = api_client.post(self.REGISTER_URL, payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(username="wannabe_admin")
        assert user.is_staff is False
        assert user.is_superuser is False
        assert response.data["user"]["is_admin"] is False

    def test_register_duplicate_username_rejected(self, api_client, regular_user):
        payload = {
            "username": regular_user.username,
            "email": "other@example.com",
            "password": "SecurePassword123!",
        }

        response = api_client.post(self.REGISTER_URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_duplicate_email_rejected(self, api_client, regular_user):
        payload = {
            "username": "unique_user",
            "email": regular_user.email,
            "password": "SecurePassword123!",
        }

        response = api_client.post(self.REGISTER_URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_missing_required_fields_rejected(self, api_client):
        response = api_client.post(
            self.REGISTER_URL, {"username": "incomplete"}, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAuthLoginAndMe:
    LOGIN_URL = "/api/auth/login"
    ME_URL = "/api/auth/me"

    def test_login_with_valid_username_returns_jwt_and_user(
        self, api_client, regular_user
    ):
        response = api_client.post(
            self.LOGIN_URL,
            {"username": regular_user.username, "password": "AlicePassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"]["username"] == regular_user.username
        assert response.data["user"]["is_admin"] is False

    def test_login_with_email_returns_jwt_and_user(self, api_client, admin_user):
        response = api_client.post(
            self.LOGIN_URL,
            {"username": admin_user.email, "password": "AdminPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["user"]["username"] == admin_user.username
        assert response.data["user"]["is_admin"] is True

    def test_login_with_invalid_password_returns_401(self, api_client, regular_user):
        response = api_client.post(
            self.LOGIN_URL,
            {"username": regular_user.username, "password": "WrongPassword!"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_requires_authentication(self, api_client):
        response = api_client.get(self.ME_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_returns_authenticated_user(self, auth_client, regular_user):
        response = auth_client.get(self.ME_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == regular_user.username
        assert response.data["email"] == regular_user.email
        assert response.data["is_admin"] is False
