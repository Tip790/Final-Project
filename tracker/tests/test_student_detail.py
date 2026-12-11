import pytest
from django.urls import reverse

from tracker.models import Submission

Status = Submission.Status
INTRO = "Intro to Honors Seminar course"
HTMX = {"HTTP_HX_REQUEST": "true"}
GRID = "tracker/partials/tracker_grid.html"


def detail_url(user):
    return reverse("tracker:student_detail", args=[user.pk])


def action_url(name, submission):
    return reverse(f"tracker:{name}_submission", args=[submission.pk])


def credit_url(user):
    return reverse("tracker:add_credit", args=[user.pk])


def card(response, requirement_name):
    return next(
        p
        for p in response.context["progress"]
        if p.requirement.name == requirement_name
    )


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


# --- Access ---------------------------------------------------------------


@pytest.mark.parametrize("user_fixture", ["staff_user", "admin_user"])
def test_staff_and_admin_see_the_students_tracker(
    client, request, user_fixture, student, submit
):
    submit(student, INTRO)
    client.force_login(request.getfixturevalue(user_fixture))

    response = client.get(detail_url(student))

    assert response.status_code == 200
    assert response.context["student"] == student
    assert len(response.context["progress"]) == 5
    assert card(response, "Intro to Honors Seminar").complete


def test_student_is_refused_and_logged_out_visitor_goes_to_login(
    client, student, django_user_model, program
):
    other = django_user_model.objects.create_user(username="other", password="x")
    url = detail_url(other)

    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={url}"

    client.force_login(student)
    assert client.get(url).status_code == 403
    assert client.get(detail_url(student)).status_code == 403


def test_inactive_students_and_staff_accounts_have_no_detail_page(
    staff_client, student, admin_user, program
):
    assert staff_client.get(detail_url(admin_user)).status_code == 404
    student.is_active = False
    student.save()
    assert staff_client.get(detail_url(student)).status_code == 404


@pytest.mark.parametrize("url_name", ["tracker:add_credit", "tracker:student_detail"])
def test_students_are_refused_staff_correction_urls(client, student, url_name):
    client.force_login(student)
    assert client.post(reverse(url_name, args=[student.pk])).status_code == 403


def test_students_cannot_undo(client, student, submit):
    approved = submit(student, INTRO)
    client.force_login(student)
    assert client.post(action_url("undo", approved)).status_code == 403
    approved.refresh_from_db()
    assert approved.status == Status.APPROVED


# --- Page contents ----------------------------------------------------------


def test_detail_page_shows_staff_actions(staff_client, student, submit):
    submit(student, INTRO)
    submit(student, "Honors Seminar course", Status.PENDING)

    content = staff_client.get(detail_url(student)).content.decode()

    assert 'data-testid="undo-form"' in content
    assert 'data-testid="review-form"' in content
    assert 'name="return_to" value="student"' in content
    # Credit forms on unlocked cards only: Intro plus the three tier-2 cards.
    assert content.count('data-testid="credit-form"') == 4
    # Student-only controls are not shown to staff.
    assert 'data-testid="submit-form"' not in content
    assert "Withdraw" not in content


def test_students_own_tracker_shows_no_staff_actions(client, student, submit):
    submit(student, INTRO)
    submit(student, "Honors Seminar course", Status.PENDING)
    client.force_login(student)

    content = client.get(reverse("tracker:my_tracker")).content.decode()

    for testid in ("undo-form", "review-form", "credit-form", "out-of-order"):
        assert f'data-testid="{testid}"' not in content


def test_grid_flags_out_of_order_requirements_after_an_undo(
    staff_client, student, submit
):
    intro = submit(student, INTRO)
    submit(student, "Service project")
    staff_client.post(action_url("undo", intro))

    response = staff_client.get(detail_url(student))

    assert card(response, "Honors Distinction Path").out_of_order
    content = response.content.decode()
    assert content.count('data-testid="out-of-order"') == 1
    assert "Out of order" in content


def test_staff_credit_is_marked_on_the_card(staff_client, student, program):
    staff_client.post(
        credit_url(student), {"option": program[INTRO].pk, "note": "In person."}
    )
    content = staff_client.get(detail_url(student)).content.decode()
    assert 'data-testid="staff-credit"' in content


# --- Actions from the detail page -------------------------------------------


@pytest.mark.parametrize(
    ("action", "status"), [("approve", Status.APPROVED), ("reject", Status.REJECTED)]
)
def test_review_from_detail_page_returns_to_it(
    staff_client, student, submit, action, status
):
    pending = submit(student, INTRO, Status.PENDING)

    response = staff_client.post(
        action_url(action, pending), {"return_to": "student", "feedback": "Noted."}
    )

    assert response.status_code == 302
    assert response.url == detail_url(student)
    pending.refresh_from_db()
    assert pending.status == status
    assert pending.feedback == "Noted."


def test_review_from_detail_page_with_htmx_returns_the_grid(
    staff_client, student, submit
):
    pending = submit(student, INTRO, Status.PENDING)

    response = staff_client.post(
        action_url("approve", pending), {"return_to": "student"}, **HTMX
    )

    assert response.status_code == 200
    assert response.templates[0].name == GRID
    assert response.context["student"] == student
    # Intro is now complete, so tier 2 unlocks in the same response.
    assert not card(response, "Honors Seminar Courses").locked


def test_pending_submission_in_a_relocked_tier_cannot_be_approved(
    staff_client, student, submit
):
    intro = submit(student, INTRO)
    seminar = submit(student, "Honors Seminar course", Status.PENDING)
    staff_client.post(action_url("undo", intro))

    response = staff_client.post(
        action_url("approve", seminar), {"return_to": "student"}, follow=True
    )
    assert response.redirect_chain == [(detail_url(student), 302)]
    errors = [str(m) for m in response.context["messages"]]
    assert len(errors) == 1
    assert "Intro to Honors Seminar" in errors[0]
    seminar.refresh_from_db()
    assert seminar.status == Status.PENDING

    response = staff_client.post(
        action_url("approve", seminar), {"return_to": "student"}, **HTMX
    )
    assert response.templates[0].name == GRID
    assert 'data-testid="review-error"' in response.content.decode()
    seminar.refresh_from_db()
    assert seminar.status == Status.PENDING


def test_queue_reviews_still_return_to_the_queue(staff_client, student, submit):
    pending = submit(student, INTRO, Status.PENDING)
    response = staff_client.post(action_url("approve", pending))
    assert response.url == reverse("tracker:review_queue")


def test_undo_with_htmx_returns_the_grid_with_flags(staff_client, student, submit):
    intro = submit(student, INTRO)
    submit(student, "Service project")

    response = staff_client.post(action_url("undo", intro), **HTMX)

    assert response.status_code == 200
    assert response.templates[0].name == GRID
    assert card(response, "Honors Distinction Path").out_of_order
    assert 'data-testid="out-of-order"' in response.content.decode()


def test_undo_keeps_existing_feedback(staff_client, student, submit):
    intro = submit(student, INTRO)
    intro.feedback = "Great work."
    intro.save()

    staff_client.post(action_url("undo", intro))

    intro.refresh_from_db()
    assert intro.feedback == "Great work."


def test_undo_of_an_inactive_students_submission_is_404(staff_client, student, submit):
    intro = submit(student, INTRO)
    student.is_active = False
    student.save()
    assert staff_client.post(action_url("undo", intro)).status_code == 404


def test_add_credit_with_htmx_returns_the_grid(staff_client, student, program):
    response = staff_client.post(
        credit_url(student), {"option": program[INTRO].pk, "note": "In person."}, **HTMX
    )

    assert response.status_code == 200
    assert response.templates[0].name == GRID
    assert card(response, "Intro to Honors Seminar").complete


def test_refused_credit_reopens_its_form_with_the_error(staff_client, student, program):
    response = staff_client.post(
        credit_url(student), {"option": program[INTRO].pk, "note": ""}
    )

    assert response.context["credit_requirement_id"] == program[INTRO].requirement_id
    content = response.content.decode()
    assert "This field is required." in content
    assert Submission.objects.count() == 0


def test_add_credit_rejects_an_unknown_option(staff_client, student, program):
    response = staff_client.post(credit_url(student), {"option": 9999, "note": "x"})
    assert response.status_code == 200
    assert Submission.objects.count() == 0


def test_add_credit_for_an_inactive_student_is_404(staff_client, student, program):
    student.is_active = False
    student.save()
    response = staff_client.post(
        credit_url(student), {"option": program[INTRO].pk, "note": "x"}
    )
    assert response.status_code == 404
    assert Submission.objects.count() == 0


def test_queue_links_each_student_to_their_detail_page(staff_client, student, submit):
    submit(student, INTRO, Status.PENDING)
    content = staff_client.get(reverse("tracker:review_queue")).content.decode()
    assert f'href="{detail_url(student)}"' in content
