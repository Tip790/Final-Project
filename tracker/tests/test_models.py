import pytest
from django.db.models import ProtectedError

from tracker.models import Submission


def test_option_to_student_is_many_to_many_through_submission(student, submit):
    submit(student, "Honors Seminar course")
    submit(student, "Honors Seminar course", Submission.Status.PENDING)
    submit(student, "Honors core class")

    assert set(student.options.values_list("name", flat=True)) == {
        "Honors Seminar course",
        "Honors core class",
    }
    # The same student-option pair may appear more than once.
    assert student.submissions.filter(option__name="Honors Seminar course").count() == 2


def test_options_with_submissions_cannot_be_deleted(student, submit, program):
    submit(student, "Honors core class")

    with pytest.raises(ProtectedError):
        program["Honors core class"].delete()
    with pytest.raises(ProtectedError):
        program["Honors core class"].requirement.delete()


def test_deleting_a_reviewer_keeps_the_submission(
    student, staff_user, submit, django_user_model
):
    sub = submit(student, "Honors core class")
    sub.reviewed_by = staff_user
    sub.save()

    staff_user.delete()
    sub.refresh_from_db()
    assert sub.reviewed_by is None


def test_deleting_a_student_deletes_their_submissions(student, submit):
    submit(student, "Honors core class")

    student.delete()
    assert Submission.objects.count() == 0
