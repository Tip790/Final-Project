import pytest
from django.urls import reverse


@pytest.mark.django_db
@pytest.mark.parametrize("url", ["/", "/tracker/"])
def test_logged_out_visitor_is_sent_to_login(client, url):
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={url}"


@pytest.mark.django_db
def test_logout_ends_the_session(client, student):
    client.force_login(student)
    response = client.post(reverse("accounts:logout"))

    assert response.url == reverse("accounts:login")
    assert client.get("/tracker/").status_code == 302


@pytest.mark.django_db
def test_base_layout_loads_tailwind_daisyui_and_htmx(client):
    html = client.get(reverse("accounts:login")).content.decode()

    assert "@tailwindcss/browser" in html
    assert "daisyui" in html
    assert "django_htmx/htmx" in html
