from tracker.models import Submission
from tracker.progress import can_submit

LOCKED = "This requirement is locked. Finish first: Intro to Honors Seminar."
COMPLETE = "This requirement is already complete."
FULL = "You already have enough points pending review to finish this requirement."


def test_submit_is_refused_when_locked_complete_or_full_counting_pending(
    student, program, submit
):
    intro = program["Intro to Honors Seminar course"]
    seminar = program["Honors Seminar course"]

    # Tier 2 is locked until Intro is complete.
    assert can_submit(student, seminar) == (False, LOCKED)
    assert can_submit(student, intro) == (True, "")

    # A complete requirement takes no more submissions.
    submit(student, "Intro to Honors Seminar course")
    assert can_submit(student, intro) == (False, COMPLETE)

    # Seminars need 2 points: one pending leaves room, two pending fill it.
    submit(student, "Honors Seminar course", Submission.Status.PENDING)
    assert can_submit(student, seminar) == (True, "")
    submit(student, "Honors Seminar course", Submission.Status.PENDING)
    assert can_submit(student, seminar) == (False, FULL)
