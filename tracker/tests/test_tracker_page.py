import pytest

from tracker.models import Submission
from tracker.tests.conftest import ALL_COMPLETE

TRACKER = "/tracker/"


@pytest.fixture
def student_client(client, student):
    client.force_login(student)
    return client


def card(response, requirement_name):
    """The card context entry for one requirement."""
    return next(
        p
        for p in response.context["progress"]
        if p.requirement.name == requirement_name
    )


def test_tracker_shows_all_five_cards_with_points_and_options(student_client, program):
    response = student_client.get(TRACKER)

    assert response.status_code == 200
    assert len(response.context["progress"]) == 5
    content = response.content.decode()
    assert content.count('data-testid="points"') == 5
    assert "0 / 2 points" in content
    assert "Service project (2 pts)" in content
    assert "Honors core class (1 pt)" in content


def test_locked_cards_show_their_blockers(student_client, program):
    response = student_client.get(TRACKER)
    content = response.content.decode()

    assert card(response, "Honors Seminar Courses").locked
    assert "Finish first: Intro to Honors Seminar" in content
    assert "Locked" in content


def test_tracker_shows_only_the_logged_in_students_progress(
    student_client, submit, django_user_model
):
    other = django_user_model.objects.create_user(username="other", password="x")
    submit(other, "Intro to Honors Seminar course")

    response = student_client.get(TRACKER)
    assert card(response, "Intro to Honors Seminar").points_earned == 0


def test_partial_progress_shows_on_the_card(student_client, student, submit):
    submit(student, "Intro to Honors Seminar course")
    submit(student, "Honors Seminar course")
    submit(student, "Honors Seminar course", Submission.Status.PENDING)

    response = student_client.get(TRACKER)
    assert "1 / 2 points" in response.content.decode()
    assert "1 of 5 requirements complete" in response.content.decode()


def test_cleared_banner_hidden_until_everything_is_complete(
    student_client, student, submit
):
    for option in ALL_COMPLETE[:-1]:
        submit(student, option)
    assert (
        'data-testid="cleared-banner"'
        not in student_client.get(TRACKER).content.decode()
    )

    submit(student, ALL_COMPLETE[-1])
    response = student_client.get(TRACKER)
    assert response.context["cleared_to_graduate"] is True
    assert 'data-testid="cleared-banner"' in response.content.decode()


def test_pending_submission_shows_on_its_card_with_withdraw(
    student_client, student, submit
):
    pending = submit(
        student, "Intro to Honors Seminar course", Submission.Status.PENDING
    )
    pending.note = "Fall 2025 schedule"
    pending.save()

    content = student_client.get(TRACKER).content.decode()
    assert "Pending review" in content
    assert "(+1 pending)" in content
    assert "Fall 2025 schedule" in content
    assert f"/tracker/submissions/{pending.pk}/withdraw/" in content


def test_reviewed_submissions_have_no_withdraw_button(student_client, student, submit):
    approved = submit(student, "Intro to Honors Seminar course")

    content = student_client.get(TRACKER).content.decode()
    assert 'data-testid="submission"' in content
    assert f"/tracker/submissions/{approved.pk}/withdraw/" not in content


def test_submit_forms_only_on_cards_that_accept_submissions(
    student_client, student, submit, program
):
    content = student_client.get(TRACKER).content.decode()
    intro = program["Intro to Honors Seminar course"]
    seminar = program["Honors Seminar course"]
    assert f"/tracker/options/{intro.pk}/submit/" in content
    assert f"/tracker/options/{seminar.pk}/submit/" not in content

    submit(student, "Intro to Honors Seminar course")
    submit(student, "Honors Seminar course", Submission.Status.PENDING)
    submit(student, "Honors Seminar course", Submission.Status.PENDING)

    content = student_client.get(TRACKER).content.decode()
    assert f"/tracker/options/{intro.pk}/submit/" not in content
    assert f"/tracker/options/{seminar.pk}/submit/" not in content
    assert (
        "You already have enough points pending review to finish this requirement."
        in content
    )
