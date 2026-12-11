from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model enforcing unique email addresses."""

    email = models.EmailField(unique=True)

    @property
    def is_admin(self) -> bool:
        return bool(self.is_staff or self.is_superuser)
