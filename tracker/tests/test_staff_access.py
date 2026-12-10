import pytest
from django.urls import reverse

QUEUE = "/staff/queue/"


@pytest.mark.django_db
def test_logged_out_visitor_is_sent_to_login(client):
    response = client.get(QUEUE)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={QUEUE}"


@pytest.mark.django_db
def test_student_is_refused(client, student):
    client.force_login(student)
    assert client.get(QUEUE).status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("user_fixture", ["staff_user", "admin_user"])
def test_staff_and_admin_are_allowed(client, request, user_fixture):
    client.force_login(request.getfixturevalue(user_fixture))
    assert client.get(QUEUE).status_code == 200
