from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.db.models import ProtectedError
from django.urls import reverse

from tracker.models import Requirement, RequirementOption, Submission
from tracker.progress import student_progress

Status = Submission.Status


def with_file(submission):
    submission.file.save("proof.pdf", ContentFile(b"%PDF-1.4 proof"))
    return Path(submission.file.path)


def test_deleting_a_student_in_admin_removes_their_submissions_and_files(
    client,
    admin_user,
    student,
    submit,
    django_user_model,
    django_capture_on_commit_callbacks,
):
    leaving = [
        with_file(submit(student, "Intro to Honors Seminar course", Status.APPROVED)),
        with_file(submit(student, "Service project", Status.PENDING)),
    ]
    other = django_user_model.objects.create_user(username="other", password="x")
    kept = with_file(submit(other, "Intro to Honors Seminar course", Status.PENDING))

    client.force_login(admin_user)
    with django_capture_on_commit_callbacks(execute=True):
        response = client.post(
            reverse("admin:accounts_user_changelist"),
            {
                "action": "delete_selected",
                "_selected_action": [student.pk],
                "post": "yes",
            },
        )

    assert response.status_code == 302
    assert not get_user_model().objects.filter(pk=student.pk).exists()
    assert not Submission.objects.filter(student_id=student.pk).exists()
    assert not any(path.exists() for path in leaving)
    # Another student's proof is untouched.
    assert kept.exists()


# --- Admin editing, protection and permissions (built normally) ---------------

DISTINCTION = "Honors Distinction Path"


def progress_for(student, name):
    return next(p for p in student_progress(student) if p.requirement.name == name)


def requirement_form_data(requirement, **changes):
    """POST data for the requirement change form, options inline unchanged."""
    options = list(requirement.options.all())
    data = {
        "name": requirement.name,
        "description": requirement.description,
        "tier": requirement.tier,
        "points_needed": requirement.points_needed,
        "options-TOTAL_FORMS": len(options),
        "options-INITIAL_FORMS": len(options),
        "options-MIN_NUM_FORMS": 0,
        "options-MAX_NUM_FORMS": 1000,
    }
    for i, option in enumerate(options):
        data[f"options-{i}-id"] = option.pk
        data[f"options-{i}-requirement"] = requirement.pk
        data[f"options-{i}-name"] = option.name
        data[f"options-{i}-points"] = option.points
    data.update(changes)
    return data


def test_admin_edits_to_points_and_tiers_apply_to_trackers_immediately(
    client, admin_user, student, submit, program
):
    submit(student, "Intro to Honors Seminar course")
    submit(student, "Honors core class")
    assert progress_for(student, DISTINCTION).points_earned == 1
    assert not progress_for(student, DISTINCTION).complete
    client.force_login(admin_user)

    # Option worth more: the student's existing approval now completes it.
    core = program["Honors core class"]
    response = client.post(
        reverse("admin:tracker_requirementoption_change", args=[core.pk]),
        {"requirement": core.requirement_id, "name": core.name, "points": 2},
    )
    assert response.status_code == 302
    assert progress_for(student, DISTINCTION).complete

    # Requirement needs more points: the complete student is incomplete again.
    distinction = Requirement.objects.get(name=DISTINCTION)
    response = client.post(
        reverse("admin:tracker_requirement_change", args=[distinction.pk]),
        requirement_form_data(distinction, points_needed=3),
    )
    assert response.status_code == 302
    item = progress_for(student, DISTINCTION)
    assert (item.points_earned, item.complete) == (2, False)

    # Moving Capstone into tier 2 unlocks it, and the tracker page shows it.
    capstone = Requirement.objects.get(name="Honors Capstone")
    assert progress_for(student, "Honors Capstone").locked
    response = client.post(
        reverse("admin:tracker_requirement_change", args=[capstone.pk]),
        requirement_form_data(capstone, tier=2),
    )
    assert response.status_code == 302
    assert not progress_for(student, "Honors Capstone").locked

    client.force_login(student)
    page = client.get(reverse("tracker:my_tracker"))
    assert "2 / 3 points" in page.content.decode()


def test_requirements_and_options_with_submissions_cannot_be_deleted(
    client, admin_user, student, submit, program
):
    submit(student, "Intro to Honors Seminar course", Submission.Status.PENDING)
    intro_option = program["Intro to Honors Seminar course"]
    intro = intro_option.requirement
    client.force_login(admin_user)

    for url in (
        reverse("admin:tracker_requirement_delete", args=[intro.pk]),
        reverse("admin:tracker_requirementoption_delete", args=[intro_option.pk]),
    ):
        response = client.post(url, {"post": "yes"})
        assert response.status_code == 200
        assert "would require deleting the following protected" in (
            response.content.decode()
        )

    assert Requirement.objects.filter(pk=intro.pk).exists()
    assert RequirementOption.objects.filter(pk=intro_option.pk).exists()
    with pytest.raises(ProtectedError):
        intro_option.delete()

    # With no submissions, deleting is allowed.
    unused = program["Presentation"]
    client.post(
        reverse("admin:tracker_requirementoption_delete", args=[unused.pk]),
        {"post": "yes"},
    )
    assert not RequirementOption.objects.filter(pk=unused.pk).exists()


def test_deleting_a_reviewer_keeps_their_reviews_with_reviewer_cleared(
    client, admin_user, staff_user, student, submit
):
    approved = submit(student, "Intro to Honors Seminar course")
    Submission.objects.filter(pk=approved.pk).update(reviewed_by=staff_user)

    client.force_login(admin_user)
    client.post(
        reverse("admin:accounts_user_changelist"),
        {
            "action": "delete_selected",
            "_selected_action": [staff_user.pk],
            "post": "yes",
        },
    )

    approved.refresh_from_db()
    assert not get_user_model().objects.filter(pk=staff_user.pk).exists()
    assert approved.reviewed_by is None
    assert approved.status == Submission.Status.APPROVED
    assert progress_for(student, "Intro to Honors Seminar").complete


def user_form_data(user, **changes):
    """POST data for the user change form."""
    data = {
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "date_joined_0": user.date_joined.strftime("%Y-%m-%d"),
        "date_joined_1": user.date_joined.strftime("%H:%M:%S"),
    }
    for flag in ("is_active", "is_staff", "is_superuser"):
        if changes.get(flag, getattr(user, flag)):
            data[flag] = "on"
    return data


def test_admin_can_deactivate_students_and_toggle_staff_status(
    client, admin_user, staff_user, student, submit, django_user_model
):
    submit(student, "Intro to Honors Seminar course", Submission.Status.PENDING)
    helper = django_user_model.objects.create_user(username="helper", password="x")
    change = "admin:accounts_user_change"
    client.force_login(admin_user)

    # Deactivate a student: they keep their history but vanish from staff pages.
    response = client.post(
        reverse(change, args=[student.pk]), user_form_data(student, is_active=False)
    )
    assert response.status_code == 302
    student.refresh_from_db()
    assert not student.is_active
    assert student.submissions.count() == 1

    # Grant staff to one user and remove it from another.
    client.post(
        reverse(change, args=[helper.pk]), user_form_data(helper, is_staff=True)
    )
    client.post(
        reverse(change, args=[staff_user.pk]),
        user_form_data(staff_user, is_staff=False),
    )
    helper.refresh_from_db()
    staff_user.refresh_from_db()
    assert helper.is_staff
    assert not staff_user.is_staff

    client.force_login(helper)
    listed = client.get(reverse("tracker:student_list"))
    usernames = [row.student.username for row in listed.context["page_obj"]]
    assert usernames == ["staffer"]  # now a student; inactive student hidden
    assert (
        list(client.get(reverse("tracker:review_queue")).context["submissions"]) == []
    )
    detail = reverse("tracker:student_detail", args=[student.pk])
    assert client.get(detail).status_code == 404

    client.force_login(staff_user)
    assert client.get(reverse("tracker:review_queue")).status_code == 403


ADMIN_MODELS = [
    "accounts_user",
    "tracker_requirement",
    "tracker_requirementoption",
    "tracker_submission",
]


def test_staff_can_open_the_admin_site_but_not_any_model(
    client, staff_user, student, submit
):
    submission = submit(student, "Intro to Honors Seminar course")
    objects = {
        "accounts_user": student.pk,
        "tracker_requirement": submission.option.requirement_id,
        "tracker_requirementoption": submission.option_id,
        "tracker_submission": submission.pk,
    }
    client.force_login(staff_user)

    index = client.get(reverse("admin:index"))
    assert index.status_code == 200
    assert "permission to view or edit anything" in index.content.decode()

    for model in ADMIN_MODELS:
        pk = objects[model]
        assert client.get(reverse(f"admin:{model}_changelist")).status_code == 403
        assert client.get(reverse(f"admin:{model}_add")).status_code == 403
        assert (
            client.get(reverse(f"admin:{model}_change", args=[pk])).status_code == 403
        )
        delete = reverse(f"admin:{model}_delete", args=[pk])
        assert client.post(delete, {"post": "yes"}).status_code == 403

    assert get_user_model().objects.filter(pk=student.pk).exists()
    assert Submission.objects.filter(pk=submission.pk).exists()


def test_admin_pages_load_for_admins(client, admin_user, student, submit):
    submission = submit(student, "Intro to Honors Seminar course")
    client.force_login(admin_user)

    for model in ADMIN_MODELS:
        assert client.get(reverse(f"admin:{model}_changelist")).status_code == 200
    change = client.get(
        reverse("admin:tracker_submission_change", args=[submission.pk])
    )
    assert change.status_code == 200
