import pytest
from django.urls import reverse

from tracker.models import Submission

LIST = reverse("tracker:student_list")
Status = Submission.Status


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


def listed(response):
    """Usernames on the current page, in order."""
    return [row.student.username for row in response.context["page_obj"]]


def test_search_matches_username_first_or_last_name_among_active_students(
    staff_client, django_user_model
):
    make = django_user_model.objects.create_user
    make(username="ada", first_name="Ada", last_name="Lovelace")
    make(username="grace", first_name="Grace", last_name="Hopper")
    make(username="lovejoy", first_name="Sam", last_name="Smith")
    make(username="xlove", first_name="Kim", last_name="Lee")
    make(username="alan", first_name="Alan", last_name="Turing")
    # Never listed: a deactivated student and a staff account, even when they match.
    make(username="lovegone", is_active=False)
    make(username="lovestaff", is_staff=True)

    everyone = staff_client.get(LIST)
    by_last_name = staff_client.get(LIST, {"q": "LOVELACE"})
    by_first_name = staff_client.get(LIST, {"q": "grace"})
    by_username_part = staff_client.get(LIST, {"q": "love"})

    assert everyone.status_code == 200
    # "staffer" is the logged-in staff_user, so it is not listed either.
    assert listed(everyone) == ["ada", "alan", "grace", "lovejoy", "xlove"]
    assert listed(by_last_name) == ["ada"]
    assert listed(by_first_name) == ["grace"]
    assert listed(by_username_part) == ["ada", "lovejoy", "xlove"]


def test_has_pending_and_missing_requirement_filters_alone_and_with_search(
    staff_client, django_user_model, program, submit
):
    make = django_user_model.objects.create_user
    ada, grace, alan, hal = (make(username=n) for n in ("ada", "grace", "alan", "hal"))
    intro = "Intro to Honors Seminar course"
    for s in (ada, grace, hal):
        submit(s, intro)
    # Ada: core class + language course combine to complete Distinction Path.
    submit(ada, "Honors core class")
    submit(ada, "Foreign language course")
    submit(ada, "Presentation", Status.PENDING)
    # Grace: only 1 of 2 Distinction points, and a rejection is not pending.
    submit(grace, "Honors core class")
    submit(grace, "Honors Seminar course", Status.REJECTED)
    # Alan: nothing approved, one pending Intro.
    submit(alan, intro, Status.PENDING)
    # Hal: Service project was approved and then undone, so it no longer counts.
    submit(hal, "Service project", Status.UNDONE)

    distinction = program["Honors core class"].requirement_id

    has_pending = staff_client.get(LIST, {"pending": "1"})
    missing = staff_client.get(LIST, {"missing": distinction})
    missing_and_pending = staff_client.get(
        LIST, {"missing": distinction, "pending": "1"}
    )
    missing_and_search = staff_client.get(LIST, {"missing": distinction, "q": "GR"})

    assert listed(has_pending) == ["ada", "alan"]
    assert listed(missing) == ["alan", "grace", "hal"]
    assert listed(missing_and_pending) == ["alan"]
    assert listed(missing_and_search) == ["grace"]


def test_sort_by_progress_puts_most_requirements_completed_first(
    staff_client, django_user_model, submit
):
    make = django_user_model.objects.create_user
    amy, bob, cal, dee, zed = (
        make(username=n) for n in ("amy", "bob", "cal", "dee", "zed")
    )
    intro = "Intro to Honors Seminar course"
    for s in (amy, bob, dee, zed):
        submit(s, intro)
    # Dee: 2 complete (Intro, Distinction via a 2-point service project).
    submit(dee, "Service project")
    submit(dee, "Presentation", Status.UNDONE)
    # Zed: 3 complete (Intro, both seminars, Presentation).
    submit(zed, "Honors Seminar course")
    submit(zed, "Honors Seminar course")
    submit(zed, "Presentation")
    # Bob: 1 complete; half a seminar requirement is not a completed requirement.
    submit(bob, "Honors Seminar course")
    # Cal: 0 complete; pending work does not count.
    submit(cal, intro, Status.PENDING)

    by_progress = staff_client.get(LIST, {"sort": "progress"})
    by_username = staff_client.get(LIST, {"sort": "username"})

    # Most completed first; ties (amy and bob, 1 each) fall back to username.
    assert listed(by_progress) == ["zed", "dee", "amy", "bob", "cal"]
    assert listed(by_username) == ["amy", "bob", "cal", "dee", "zed"]


# --- Access ---------------------------------------------------------------

HTMX = {"HTTP_HX_REQUEST": "true"}
RESULTS = "tracker/partials/student_results.html"


def test_logged_out_visitor_is_sent_to_login(client, db):
    response = client.get(LIST)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={LIST}"


def test_student_is_refused(client, student):
    client.force_login(student)
    assert client.get(LIST).status_code == 403


def test_admin_is_allowed(client, admin_user):
    client.force_login(admin_user)
    assert client.get(LIST).status_code == 200


# --- Pagination -----------------------------------------------------------


def test_twenty_per_page_and_page_links_keep_search_filter_and_sort(
    staff_client, django_user_model
):
    for i in range(45):
        django_user_model.objects.create_user(username=f"s{i:02}")
    django_user_model.objects.create_user(username="zz-not-matched")
    params = {"q": "s", "sort": "progress", "missing": "", "pending": ""}

    first = staff_client.get(LIST, params)
    last = staff_client.get(LIST, params | {"page": 3})

    assert len(listed(first)) == 20
    assert listed(last) == [f"s{i}" for i in range(40, 45)]
    assert first.context["page_obj"].paginator.count == 45
    html = first.content.decode()
    assert 'href="?q=s&amp;sort=progress&amp;missing=&amp;pending=&amp;page=2"' in html
    assert "Page 1 of 3" in html


def test_out_of_range_or_bad_page_falls_back_to_a_real_page(
    staff_client, django_user_model
):
    for i in range(21):
        django_user_model.objects.create_user(username=f"s{i:02}")

    assert staff_client.get(LIST, {"page": 99}).context["page_obj"].number == 2
    assert staff_client.get(LIST, {"page": "x"}).context["page_obj"].number == 1


# --- Page contents --------------------------------------------------------


def test_rows_show_name_progress_pending_count_and_detail_link(
    staff_client, django_user_model, submit
):
    ada = django_user_model.objects.create_user(
        username="ada", first_name="Ada", last_name="Lovelace"
    )
    submit(ada, "Intro to Honors Seminar course")
    submit(ada, "Honors Seminar course", Status.PENDING)
    submit(ada, "Presentation", Status.PENDING)

    html = staff_client.get(LIST).content.decode()

    assert "Ada Lovelace" in html
    assert "1 of 5" in html
    assert "2 pending" in html
    assert reverse("tracker:student_detail", args=[ada.pk]) in html


def test_controls_keep_their_values_and_list_every_requirement(staff_client, program):
    seminars = program["Honors Seminar course"].requirement

    response = staff_client.get(
        LIST,
        {"q": "ada", "pending": "1", "missing": seminars.pk, "sort": "progress"},
    )
    html = response.content.decode()

    assert 'value="ada"' in html
    assert f'<option value="{seminars.pk}" selected>' in html
    assert '<option value="progress" selected>' in html
    assert 'value="1" class="checkbox checkbox-sm" checked' in html
    for name in ("Intro to Honors Seminar", "Honors Capstone"):
        assert name in html


def test_no_matches_shows_an_empty_state(staff_client):
    response = staff_client.get(LIST, {"q": "nobody"})
    assert 'data-testid="students-empty"' in response.content.decode()


def test_bad_missing_or_sort_values_are_ignored(staff_client, django_user_model):
    for name in ("bea", "abe"):
        django_user_model.objects.create_user(username=name)

    response = staff_client.get(LIST, {"missing": "abc", "sort": "nonsense"})

    assert listed(response) == ["abe", "bea"]


def test_staff_nav_links_to_the_student_list(staff_client):
    html = staff_client.get(reverse("tracker:review_queue")).content.decode()
    assert f'href="{LIST}"' in html


# --- HTMX -----------------------------------------------------------------


def test_without_htmx_the_full_page_with_the_form_is_returned(staff_client):
    response = staff_client.get(LIST, {"q": "a"})
    assert response.templates[0].name == "tracker/student_list.html"
    assert 'role="search"' in response.content.decode()


def test_htmx_request_returns_only_the_results_table(staff_client, django_user_model):
    django_user_model.objects.create_user(username="ada")

    response = staff_client.get(LIST, {"q": "ada"}, **HTMX)

    assert response.templates[0].name == RESULTS
    html = response.content.decode()
    assert "ada" in html
    assert 'role="search"' not in html
    assert "<html" not in html
    assert "HX-Request" in response["Vary"]


def test_htmx_history_restore_gets_the_full_page(staff_client):
    response = staff_client.get(LIST, HTTP_HX_HISTORY_RESTORE_REQUEST="true", **HTMX)
    assert response.templates[0].name == "tracker/student_list.html"
