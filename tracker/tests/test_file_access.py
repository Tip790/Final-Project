from django.core.files.base import ContentFile
from django.urls import reverse

from tracker.models import Submission

PROOF = b"%PDF-1.4 proof of the intro seminar"


def file_url(submission):
    return reverse("tracker:submission_file", args=[submission.pk])


def body(response):
    if response.streaming:
        return b"".join(response.streaming_content)
    return response.content


def test_file_is_served_only_to_its_owner_and_staff(
    client, student, staff_user, submit, django_user_model
):
    submission = submit(
        student, "Intro to Honors Seminar course", Submission.Status.PENDING
    )
    submission.file.save("proof.pdf", ContentFile(PROOF))

    # Logged out: sent to login, like every other tracker page.
    response = client.get(file_url(submission))
    assert response.status_code == 302
    assert response.url.startswith(reverse("accounts:login"))

    # Owner and staff get the file.
    for user in (student, staff_user):
        client.force_login(user)
        response = client.get(file_url(submission))
        assert response.status_code == 200
        assert body(response) == PROOF

    # Another student gets a 404, so the file's existence is not confirmed.
    other = django_user_model.objects.create_user(username="other", password="x")
    client.force_login(other)
    assert client.get(file_url(submission)).status_code == 404

    # A note-only submission has no file to serve, even for its owner.
    note_only = submit(
        student, "Intro to Honors Seminar course", Submission.Status.PENDING
    )
    note_only.note = "Took the seminar in Fall 2025; no syllabus available."
    note_only.save()
    client.force_login(student)
    assert client.get(file_url(note_only)).status_code == 404
