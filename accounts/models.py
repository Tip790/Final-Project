from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Project user. A regular user is a Student, is_staff is Staff, is_superuser is Admin.

    First and last name are optional (blank=True on AbstractUser already).
    """
