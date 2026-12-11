import re

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from tracker.models import Submission

TRACKER = reverse("tracker:my_tracker")
HTMX = {"HTTP_HX_REQUEST": "true"}


@pytest.fixture
def student_client(client, student):
    client.force_login(student)
    return client


def submit_url(option):
    return reverse("tracker:submit_proof", args=[option.pk])


def test_submit_creates_a_pending_submission_and_redirects(
    student_client, student, program
):
    intro = program["Intro to Honors Seminar course"]
    response = student_client.post(
        submit_url(intro),
        {"note": "Fall 2025", "file": SimpleUploadedFile("My Schedule.pdf", b"%PDF")},
    )

    assert response.status_code == 302
    assert response.url == TRACKER
    submission = Submission.objects.get()
    assert submission.student == student
    assert submission.option == intro
    assert submission.status == Submission.Status.PENDING
    assert submission.note == "Fall 2025"
    assert submission.staff_credit is False


def test_stored_file_names_are_random(student_client, program):
    intro = program["Intro to Honors Seminar course"]
    for _ in range(2):
        student_client.post(
            submit_url(intro),
            {"file": SimpleUploadedFile("My Schedule.PDF", b"%PDF")},
        )
        Submission.objects.update(status=Submission.Status.REJECTED)

    names = [s.file.name for s in Submission.objects.all()]
    assert len(set(names)) == 2
    for name in names:
        assert name.startswith("submissions/")
        assert name.endswith(".pdf")
        assert "Schedule" not in name


def test_refused_submission_shows_the_reason_and_saves_nothing(student_client, program):
    response = student_client.post(
        submit_url(program["Honors Seminar course"]), {"note": "Too early"}
    )

    assert response.status_code == 200
    assert not Submission.objects.exists()
    assert (
        "This requirement is locked. Finish first: Intro to Honors Seminar."
        in response.content.decode()
    )


def test_invalid_form_shows_errors_and_saves_nothing(student_client, program):
    response = student_client.post(
        submit_url(program["Intro to Honors Seminar course"]), {"note": ""}
    )

    assert response.status_code == 200
    assert not Submission.objects.exists()
    assert "Add a file, a note, or both." in response.content.decode()


def test_htmx_submit_returns_the_grid_with_the_pending_submission(
    student_client, program
):
    response = student_client.post(
        submit_url(program["Intro to Honors Seminar course"]),
        {"note": "Fall 2025"},
        **HTMX,
    )

    assert response.status_code == 200
    content = response.content.decode()
    assert content.lstrip().startswith('<div id="tracker-grid">')
    assert "<html" not in content
    assert "(+1 pending)" in content
    assert "Fall 2025" in content


def test_htmx_invalid_submit_returns_the_grid_with_errors(student_client, program):
    response = student_client.post(
        submit_url(program["Intro to Honors Seminar course"]), {}, **HTMX
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert content.lstrip().startswith('<div id="tracker-grid">')
    assert "Add a file, a note, or both." in content


def test_submit_requires_login_and_post(client, student, program):
    url = submit_url(program["Intro to Honors Seminar course"])
    response = client.post(url, {"note": "x"})
    assert response.status_code == 302
    assert response.url.startswith(reverse("accounts:login"))

    client.force_login(student)
    assert client.get(url).status_code == 405
    assert not Submission.objects.exists()


def test_htmx_withdraw_returns_the_grid(student_client, student, submit):
    pending = submit(
        student, "Intro to Honors Seminar course", Submission.Status.PENDING
    )
    url = reverse("tracker:withdraw_submission", args=[pending.pk])

    response = student_client.post(url, **HTMX)

    assert response.status_code == 200
    assert response.content.decode().lstrip().startswith('<div id="tracker-grid">')
    assert not Submission.objects.exists()


def open_requirement_rows(content):
    """Ids of the requirement rows rendered open (expanded)."""
    return re.findall(r'<details[^>]*id="(requirement-\d+)"[^>]*\bopen\b', content)


def test_invalid_submit_reopens_only_that_requirements_row(student_client, program):
    intro = program["Intro to Honors Seminar course"]

    assert open_requirement_rows(student_client.get(TRACKER).content.decode()) == []
    response = student_client.post(submit_url(intro), {}, **HTMX)

    rows = open_requirement_rows(response.content.decode())
    assert rows == [f"requirement-{intro.requirement_id}"]
