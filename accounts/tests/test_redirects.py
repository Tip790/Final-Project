import pytest
from django.urls import reverse

from conftest import PASSWORD

TRACKER = "/tracker/"
QUEUE = "/staff/queue/"


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("user_fixture", "expected"),
    [("student", TRACKER), ("staff_user", QUEUE), ("admin_user", QUEUE)],
)
def test_login_and_home_redirect_by_role(client, request, user_fixture, expected):
    user = request.getfixturevalue(user_fixture)

    login = client.post(
        reverse("accounts:login"),
        {"username": user.username, "password": PASSWORD},
        follow=True,
    )
    assert login.redirect_chain[-1][0] == expected

    home = client.get("/")
    assert home.status_code == 302
    assert home.url == expected
