import pytest

PASSWORD = "S3cure-pass-phrase"


@pytest.fixture
def student(django_user_model):
    return django_user_model.objects.create_user(username="student", password=PASSWORD)


@pytest.fixture
def staff_user(django_user_model):
    return django_user_model.objects.create_user(
        username="staffer", password=PASSWORD, is_staff=True
    )


@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_superuser(
        username="boss", password=PASSWORD
    )
