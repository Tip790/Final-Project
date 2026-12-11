from pathlib import Path

from django.core.files.base import ContentFile
from django.urls import reverse

from tracker.models import Submission

Status = Submission.Status


def withdraw_url(submission):
    return reverse("tracker:withdraw_submission", args=[submission.pk])


def with_file(submission):
    submission.file.save("proof.pdf", ContentFile(b"%PDF-1.4 proof"))
    return Path(submission.file.path)


def test_student_can_withdraw_only_their_own_pending_submissions(
    client, student, submit, django_user_model
):
    client.force_login(student)

    # Own pending submission: deleted along with its file.
    pending = submit(student, "Intro to Honors Seminar course", Status.PENDING)
    file_path = with_file(pending)
    response = client.post(withdraw_url(pending))
    assert response.status_code == 302
    assert response.url == reverse("tracker:my_tracker")
    assert not Submission.objects.filter(pk=pending.pk).exists()
    assert not file_path.exists()

    # Reviewed submissions and other students' submissions: refused, untouched.
    other = django_user_model.objects.create_user(username="other", password="x")
    refused = [
        submit(student, "Intro to Honors Seminar course", Status.APPROVED),
        submit(student, "Intro to Honors Seminar course", Status.REJECTED),
        submit(student, "Intro to Honors Seminar course", Status.UNDONE),
        submit(other, "Intro to Honors Seminar course", Status.PENDING),
    ]
    for submission in refused:
        kept_file = with_file(submission)
        assert client.post(withdraw_url(submission)).status_code == 404
        assert Submission.objects.filter(pk=submission.pk).exists()
        assert kept_file.exists()
