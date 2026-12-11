"""Progress rules: plain Python, no request or template dependencies.

Completion is never stored; everything here is calculated from a student's
approved submissions and the current requirement settings.
"""

from dataclasses import dataclass, field


@dataclass
class RequirementProgress:
    requirement: object
    points_earned: int = 0
    points_pending: int = 0
    complete: bool = False
    locked: bool = False
    blockers: list = field(default_factory=list)
    out_of_order: bool = False


def points_by_requirement(approved_submissions):
    """Sum option points per requirement id. Different options of one requirement combine."""
    totals = {}
    for sub in approved_submissions:
        req_id = sub.option.requirement_id
        totals[req_id] = totals.get(req_id, 0) + sub.option.points
    return totals


def student_progress(student):
    """Return one RequirementProgress per requirement, in tier order."""
    from .models import Requirement, Submission

    mine = Submission.objects.filter(student=student).select_related("option")
    points = points_by_requirement(mine.filter(status=Submission.Status.APPROVED))
    pending = points_by_requirement(mine.filter(status=Submission.Status.PENDING))

    progress = []
    for req in Requirement.objects.prefetch_related("options"):
        earned = points.get(req.pk, 0)
        progress.append(
            RequirementProgress(
                requirement=req,
                points_earned=earned,
                points_pending=pending.get(req.pk, 0),
                complete=earned >= req.points_needed,
            )
        )
    apply_tier_locks(progress)
    return progress


def completed_requirements_by_student(students):
    """{student pk: set of completed requirement pks} for many students at once.

    Uses the same rule as `student_progress`: a requirement is complete when its
    approved points reach `points_needed`. One query for all the submissions.
    """
    from .models import Requirement, Submission

    needed = dict(Requirement.objects.values_list("pk", "points_needed"))
    approved = Submission.objects.filter(
        student__in=students, status=Submission.Status.APPROVED
    ).select_related("option")
    by_student = {student.pk: [] for student in students}
    for sub in approved:
        by_student[sub.student_id].append(sub)
    return {
        student_pk: {
            req_pk
            for req_pk, earned in points_by_requirement(subs).items()
            if earned >= needed[req_pk]
        }
        for student_pk, subs in by_student.items()
    }


def apply_tier_locks(progress):
    """Lock each requirement while any requirement in a lower tier is incomplete.

    `blockers` names those incomplete lower-tier requirements, in tier order.
    """
    ordered = sorted(progress, key=lambda p: (p.requirement.tier, p.requirement.pk))
    for p in progress:
        p.blockers = [
            other.requirement.name
            for other in ordered
            if other.requirement.tier < p.requirement.tier and not other.complete
        ]
        p.locked = bool(p.blockers)
        # Approved work kept in a tier that is locked again (after an undo).
        p.out_of_order = p.locked and p.points_earned > 0


def submit_eligibility(item):
    """Whether a student may submit toward this requirement: (allowed, reason).

    Allowed only when its tier is unlocked, it is not complete, and approved
    plus pending points are still below the target.
    """
    if item.locked:
        blockers = ", ".join(item.blockers)
        return False, f"This requirement is locked. Finish first: {blockers}."
    if item.complete:
        return False, "This requirement is already complete."
    if item.points_earned + item.points_pending >= item.requirement.points_needed:
        return False, (
            "You already have enough points pending review to finish this requirement."
        )
    return True, ""


def can_submit(student, option):
    """Whether `student` may submit toward `option`: (allowed, reason)."""
    return submit_eligibility(requirement_progress(student, option.requirement_id))


def requirement_progress(student, requirement_id):
    """The student's RequirementProgress for one requirement."""
    return next(
        p for p in student_progress(student) if p.requirement.pk == requirement_id
    )


def staff_tier_check(student, option):
    """Whether staff may give `student` approved credit toward `option` now:
    (allowed, reason). Allowed only while the requirement's tier is unlocked.
    """
    item = requirement_progress(student, option.requirement_id)
    if item.locked:
        blockers = ", ".join(item.blockers)
        return False, (
            f"{item.requirement.name} is locked for {student}. "
            f"They must finish first: {blockers}."
        )
    return True, ""


def can_approve(submission):
    """Whether staff may approve this pending submission now: (allowed, reason)."""
    return staff_tier_check(submission.student, submission.option)


def can_add_credit(student, option):
    """Whether staff may add credit toward `option` for `student`: (allowed, reason)."""
    return staff_tier_check(student, option)


def completed_count(progress):
    return sum(1 for p in progress if p.complete)


def is_cleared_to_graduate(progress):
    """True when every requirement is complete. Calculated, never stored."""
    return bool(progress) and all(p.complete for p in progress)
