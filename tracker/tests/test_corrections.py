from django.urls import reverse
from django.utils import timezone

from tracker.models import Submission
from tracker.progress import student_progress

Status = Submission.Status
INTRO = "Intro to Honors Seminar course"


def by_name(progress):
    return {p.requirement.name: p for p in progress}


def undo_url(submission):
    return reverse("tracker:undo_submission", args=[submission.pk])


def detail_url(student):
    return reverse("tracker:student_detail", args=[student.pk])


def test_undo_marks_approval_undone_records_reviewer_and_recalculates(
    client, staff_user, student, submit
):
    intro = submit(student, INTRO)
    submit(student, "Honors Seminar course")
    client.force_login(staff_user)
    before = timezone.now()

    response = client.post(undo_url(intro))

    after = timezone.now()
    assert response.status_code == 302
    assert response.url == detail_url(student)

    intro.refresh_from_db()
    assert intro.status == Status.UNDONE
    assert intro.reviewed_by == staff_user
    assert before <= intro.reviewed_at <= after

    progress = by_name(student_progress(student))
    assert progress["Intro to Honors Seminar"].points_earned == 0
    assert progress["Intro to Honors Seminar"].complete is False
    assert progress["Honors Seminar Courses"].locked is True

    # Only approved submissions can be undone; anything else is a 404.
    for status in (Status.PENDING, Status.REJECTED, Status.UNDONE):
        other = submit(student, "Mock interview", status)
        assert client.post(undo_url(other)).status_code == 404
        other.refresh_from_db()
        assert other.status == status
        assert other.reviewed_by is None


def credit_url(student):
    return reverse("tracker:add_credit", args=[student.pk])


def test_add_credit_creates_approved_staff_credit_and_obeys_tier_locks(
    client, staff_user, student, program
):
    client.force_login(staff_user)
    intro = program[INTRO]
    before = timezone.now()

    response = client.post(
        credit_url(student), {"option": intro.pk, "note": "Attended in person."}
    )

    after = timezone.now()
    assert response.status_code == 302
    assert response.url == detail_url(student)
    credit = Submission.objects.get(student=student)
    assert credit.option == intro
    assert credit.status == Status.APPROVED
    assert credit.staff_credit is True
    assert credit.note == "Attended in person."
    assert credit.reviewed_by == staff_user
    assert before <= credit.reviewed_at <= after

    # A blank note is refused and nothing is created.
    seminar = program["Honors Seminar course"]
    response = client.post(credit_url(student), {"option": seminar.pk, "note": "  "})
    assert response.status_code == 200
    assert Submission.objects.filter(student=student).count() == 1

    # Capstone is locked (tier 2 isn't complete), so credit is refused with a reason.
    capstone = program["Honors Capstone course"]
    response = client.post(
        credit_url(student), {"option": capstone.pk, "note": "Finished offline."}
    )
    assert response.status_code == 200
    assert Submission.objects.filter(student=student).count() == 1
    content = response.content.decode()
    assert 'data-testid="credit-error"' in content
    assert "Honors Distinction Path" in content
