from tracker.models import Requirement, Submission
from tracker.progress import (
    completed_count,
    is_cleared_to_graduate,
    student_progress,
)
from tracker.tests.conftest import ALL_COMPLETE


def by_name(progress):
    return {p.requirement.name: p for p in progress}


def test_points_from_different_options_combine_and_only_approved_count(student, submit):
    submit(student, "Honors core class")
    submit(student, "Foreign language course")
    submit(student, "Service project", status=Submission.Status.PENDING)
    submit(student, "Study abroad / high-impact experience", Submission.Status.REJECTED)

    path = by_name(student_progress(student))["Honors Distinction Path"]

    assert path.points_earned == 2
    assert path.complete is True


def test_tier_is_locked_until_lower_tiers_complete_and_names_its_blockers(
    student, submit
):
    before = by_name(student_progress(student))
    assert before["Intro to Honors Seminar"].locked is False
    assert before["Honors Seminar Courses"].locked is True
    assert before["Honors Seminar Courses"].blockers == ["Intro to Honors Seminar"]

    submit(student, "Intro to Honors Seminar course")
    submit(student, "Honors Seminar course")

    after = by_name(student_progress(student))
    assert after["Honors Seminar Courses"].locked is False
    assert after["Honors Seminar Courses"].blockers == []
    assert after["Honors Capstone"].locked is True
    assert after["Honors Capstone"].blockers == [
        "Honors Distinction Path",
        "Honors Seminar Courses",
        "Mock Interview or Presentation",
    ]


def test_partial_progress_is_not_complete(student, submit):
    submit(student, "Intro to Honors Seminar course")
    submit(student, "Honors Seminar course")

    seminars = by_name(student_progress(student))["Honors Seminar Courses"]
    assert seminars.points_earned == 1
    assert seminars.complete is False


def test_points_beyond_the_target_still_count_as_complete(student, submit):
    submit(student, "Service project")
    submit(student, "Honors core class")

    path = by_name(student_progress(student))["Honors Distinction Path"]
    assert path.points_earned == 3
    assert path.complete is True


def test_undone_submissions_do_not_count(student, submit):
    submit(student, "Intro to Honors Seminar course", Submission.Status.UNDONE)

    intro = by_name(student_progress(student))["Intro to Honors Seminar"]
    assert intro.points_earned == 0


def test_other_students_submissions_do_not_count(student, submit, django_user_model):
    other = django_user_model.objects.create_user(username="other", password="x")
    submit(other, "Intro to Honors Seminar course")

    intro = by_name(student_progress(student))["Intro to Honors Seminar"]
    assert intro.points_earned == 0


def test_not_cleared_to_graduate_until_every_requirement_is_complete(student, submit):
    for option in ALL_COMPLETE[:-1]:
        submit(student, option)

    progress = student_progress(student)
    assert completed_count(progress) == 4
    assert is_cleared_to_graduate(progress) is False

    submit(student, ALL_COMPLETE[-1])

    progress = student_progress(student)
    assert completed_count(progress) == 5
    assert is_cleared_to_graduate(progress) is True


def test_no_requirements_means_not_cleared(db, student):
    assert is_cleared_to_graduate(student_progress(student)) is False


def test_rule_edits_apply_immediately(student, submit):
    submit(student, "Intro to Honors Seminar course")
    assert by_name(student_progress(student))["Intro to Honors Seminar"].complete

    Requirement.objects.filter(name="Intro to Honors Seminar").update(points_needed=2)

    progress = by_name(student_progress(student))
    assert progress["Intro to Honors Seminar"].complete is False
    assert progress["Honors Seminar Courses"].locked is True
