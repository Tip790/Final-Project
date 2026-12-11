from datetime import timedelta

from django.core.files.base import ContentFile
from django.urls import reverse
from django.utils import timezone

from tracker.models import Submission

QUEUE = reverse("tracker:review_queue")
Status = Submission.Status


def created(submission, days_ago):
    """Backdate a submission so queue order can be checked."""
    Submission.objects.filter(pk=submission.pk).update(
        created_at=timezone.now() - timedelta(days=days_ago)
    )
    return submission


def test_queue_lists_pending_submissions_from_active_students_oldest_first(
    client, staff_user, student, submit, django_user_model
):
    other = django_user_model.objects.create_user(username="other", password="x")
    inactive = django_user_model.objects.create_user(
        username="gone", password="x", is_active=False
    )
    intro = "Intro to Honors Seminar course"

    newest = created(submit(student, intro, Status.PENDING), days_ago=1)
    oldest = created(submit(other, intro, Status.PENDING), days_ago=5)
    middle = created(submit(student, "Presentation", Status.PENDING), days_ago=3)
    # Not in the queue: reviewed submissions and an inactive student's pending one.
    created(submit(student, intro, Status.APPROVED), days_ago=9)
    created(submit(student, intro, Status.REJECTED), days_ago=9)
    created(submit(student, intro, Status.UNDONE), days_ago=9)
    created(submit(inactive, intro, Status.PENDING), days_ago=9)

    client.force_login(staff_user)
    response = client.get(QUEUE)

    assert response.status_code == 200
    assert list(response.context["submissions"]) == [oldest, middle, newest]


def test_queue_rows_show_student_requirement_note_and_file_link(
    client, staff_user, submit, django_user_model
):
    ada = django_user_model.objects.create_user(
        username="ada", password="x", first_name="Ada", last_name="Lovelace"
    )
    sub = submit(ada, "Intro to Honors Seminar course", Status.PENDING)
    sub.note = "Took it Fall 2025"
    sub.file.save("proof.pdf", ContentFile(b"%PDF-1.4"))
    client.force_login(staff_user)

    html = client.get(QUEUE).content.decode()

    assert "Ada Lovelace" in html
    assert "Intro to Honors Seminar" in html
    assert "Took it Fall 2025" in html
    assert reverse("tracker:submission_file", args=[sub.pk]) in html
    assert reverse("tracker:approve_submission", args=[sub.pk]) in html
    assert reverse("tracker:reject_submission", args=[sub.pk]) in html


def test_empty_queue_says_so(client, staff_user, program):
    client.force_login(staff_user)
    response = client.get(QUEUE)
    assert b'data-testid="queue-empty"' in response.content
