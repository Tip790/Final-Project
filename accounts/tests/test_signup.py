import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

SIGNUP = reverse("accounts:signup")
GOOD_PASSWORD = "Maroon-Buffalo-42"


def signup_data(**overrides):
    data = {
        "username": "newstudent",
        "password1": GOOD_PASSWORD,
        "password2": GOOD_PASSWORD,
    }
    data.update(overrides)
    return data


@pytest.mark.django_db
def test_signup_page_renders(client):
    response = client.get(SIGNUP)
    assert response.status_code == 200
    assert b'name="first_name"' in response.content
    assert b'name="email"' not in response.content


@pytest.mark.django_db
def test_signup_creates_student_with_names_and_logs_in(client):
    response = client.post(SIGNUP, signup_data(first_name="Ada", last_name="Lovelace"))

    user = get_user_model().objects.get(username="newstudent")
    assert (user.first_name, user.last_name) == ("Ada", "Lovelace")
    assert not user.is_staff
    assert not user.is_superuser
    assert response.status_code == 302
    assert client.get(response.url).url == "/tracker/"


@pytest.mark.django_db
def test_signup_names_are_optional(client):
    client.post(SIGNUP, signup_data())

    user = get_user_model().objects.get(username="newstudent")
    assert (user.first_name, user.last_name) == ("", "")


@pytest.mark.django_db
def test_signup_rejects_taken_username(client, student):
    response = client.post(SIGNUP, signup_data(username=student.username))

    assert response.status_code == 200
    assert "username" in response.context["form"].errors
    assert b"already exists" in response.content


@pytest.mark.django_db
def test_signup_rejects_weak_password(client):
    response = client.post(SIGNUP, signup_data(password1="123", password2="123"))

    assert response.status_code == 200
    assert "password2" in response.context["form"].errors
    assert not get_user_model().objects.filter(username="newstudent").exists()
