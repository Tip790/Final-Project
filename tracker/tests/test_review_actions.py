import pytest
from django.urls import reverse
from django.utils import timezone

from tracker.models import Submission
from tracker.tests.conftest import ALL_COMPLETE

QUEUE = reverse("tracker:review_queue")
Status = Submission.Status
INTRO = "Intro to Honors Seminar course"
HTMX = {"HTTP_HX_REQUEST": "true"}


def action_url(name, submission):
    return reverse(f"tracker:{name}_submission", args=[submission.pk])


def test_approve_and_reject_record_status_reviewer_and_time(
    client, staff_user, student, submit, django_user_model
):
    other = django_user_model.objects.create_user(username="other", password="x")
    to_approve = submit(student, INTRO, Status.PENDING)
    to_reject = submit(other, INTRO, Status.PENDING)
    client.force_login(staff_user)
    before = timezone.now()

    approved = client.post(
        action_url("approve", to_approve), {"feedback": "  Great proof, thanks!  "}
    )
    rejected = client.post(
        action_url("reject", to_reject), {"feedback": "Screenshot is unreadable."}
    )

    after = timezone.now()
    for response in (approved, rejected):
        assert response.status_code == 302
        assert response.url == QUEUE

    to_approve.refresh_from_db()
    assert to_approve.status == Status.APPROVED
    assert to_approve.reviewed_by == staff_user
    assert before <= to_approve.reviewed_at <= after
    assert to_approve.feedback == "Great proof, thanks!"

    to_reject.refresh_from_db()
    assert to_reject.status == Status.REJECTED
    assert to_reject.reviewed_by == staff_user
    assert before <= to_reject.reviewed_at <= after
    assert to_reject.feedback == "Screenshot is unreadable."


def test_approving_in_a_locked_tier_is_refused(client, staff_user, student, submit):
    # Intro isn't complete, so tier 2 and Capstone (tier 3) are locked.
    capstone = submit(student, "Honors Capstone course", Status.PENDING)
    client.force_login(staff_user)

    response = client.post(action_url("approve", capstone), follow=True)

    assert response.redirect_chain == [(QUEUE, 302)]
    capstone.refresh_from_db()
    assert capstone.status == Status.PENDING
    assert capstone.reviewed_by is None
    assert capstone.reviewed_at is None
    errors = [str(m) for m in response.context["messages"]]
    assert len(errors) == 1
    assert "locked" in errors[0]
    assert "Intro to Honors Seminar" in errors[0]

    # Once every lower tier is complete, the lock lifts and approval goes through.
    for option in ALL_COMPLETE[:-1]:  # everything but the Capstone itself
        submit(student, option, Status.APPROVED)
    client.post(action_url("approve", capstone))
    capstone.refresh_from_db()
    assert capstone.status == Status.APPROVED


def test_htmx_approve_and_reject_return_an_empty_body_to_remove_the_row(
    client, staff_user, student, submit, django_user_model
):
    other = django_user_model.objects.create_user(username="other", password="x")
    to_approve = submit(student, INTRO, Status.PENDING)
    to_reject = submit(other, INTRO, Status.PENDING)
    client.force_login(staff_user)

    approved = client.post(action_url("approve", to_approve), **HTMX)
    rejected = client.post(action_url("reject", to_reject), {"feedback": ""}, **HTMX)

    for response in (approved, rejected):
        assert response.status_code == 200
        assert response.content == b""
    to_approve.refresh_from_db()
    to_reject.refresh_from_db()
    assert to_approve.status == Status.APPROVED
    assert to_reject.status == Status.REJECTED
    assert to_reject.feedback == ""


def test_htmx_refused_approval_keeps_the_row_and_shows_the_reason(
    client, staff_user, student, submit
):
    capstone = submit(student, "Honors Capstone course", Status.PENDING)
    client.force_login(staff_user)

    response = client.post(action_url("approve", capstone), **HTMX)

    assert response.status_code == 200
    html = response.content.decode()
    assert f'id="queue-row-{capstone.pk}"' in html
    assert 'data-testid="row-error"' in html
    assert "Intro to Honors Seminar" in html
    capstone.refresh_from_db()
    assert capstone.status == Status.PENDING


def test_refused_approval_message_shows_on_the_queue_page(
    client, staff_user, student, submit
):
    capstone = submit(student, "Honors Capstone course", Status.PENDING)
    client.force_login(staff_user)
    response = client.post(action_url("approve", capstone), follow=True)
    assert b'data-testid="message"' in response.content
    assert b"locked" in response.content


@pytest.mark.parametrize("action", ["approve", "reject"])
@pytest.mark.parametrize("status", [Status.APPROVED, Status.REJECTED, Status.UNDONE])
def test_only_pending_submissions_can_be_reviewed(
    client, staff_user, student, submit, action, status
):
    sub = submit(student, INTRO, status)
    client.force_login(staff_user)
    assert client.post(action_url(action, sub)).status_code == 404
    sub.refresh_from_db()
    assert sub.status == status
    assert sub.reviewed_by is None


@pytest.mark.parametrize("action", ["approve", "reject"])
def test_students_are_refused_and_logged_out_visitors_sent_to_login(
    client, student, submit, action
):
    sub = submit(student, INTRO, Status.PENDING)
    url = action_url(action, sub)

    response = client.post(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={url}"

    client.force_login(student)
    assert client.post(url).status_code == 403
    sub.refresh_from_db()
    assert sub.status == Status.PENDING


@pytest.mark.parametrize("action", ["approve", "reject"])
def test_review_actions_require_post(client, staff_user, student, submit, action):
    sub = submit(student, INTRO, Status.PENDING)
    client.force_login(staff_user)
    assert client.get(action_url(action, sub)).status_code == 405


def test_student_sees_feedback_and_can_resubmit_after_rejection(
    client, staff_user, student, submit
):
    sub = submit(student, INTRO, Status.PENDING)
    client.force_login(staff_user)
    client.post(action_url("reject", sub), {"feedback": "Wrong semester."})

    client.force_login(student)
    tracker = client.get(reverse("tracker:my_tracker")).content.decode()
    assert "Staff feedback: Wrong semester." in tracker
    assert "Rejected" in tracker

    option = sub.option
    response = client.post(
        reverse("tracker:submit_proof", args=[option.pk]), {"note": "Spring 2026"}
    )
    assert response.status_code == 302
    assert Submission.objects.filter(
        student=student, option=option, status=Status.PENDING
    ).exists()


def test_student_sees_staff_feedback_on_an_approved_submission(
    client, staff_user, student, submit
):
    sub = submit(student, INTRO, Status.PENDING)
    client.force_login(staff_user)
    client.post(action_url("approve", sub), {"feedback": "Nice work on this one."})

    client.force_login(student)
    tracker = client.get(reverse("tracker:my_tracker")).content.decode()
    assert "Approved" in tracker
    assert "Staff feedback: Nice work on this one." in tracker
