"""Progress rules: plain Python, no request or template dependencies.

Completion is never stored; everything here is calculated from a student's
approved submissions and the current requirement settings.
"""

from dataclasses import dataclass, field


@dataclass
class RequirementProgress:
    requirement: object
    points_earned: int = 0
    complete: bool = False
    locked: bool = False
    blockers: list = field(default_factory=list)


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

    approved = Submission.objects.filter(
        student=student, status=Submission.Status.APPROVED
    ).select_related("option")
    points = points_by_requirement(approved)

    progress = []
    for req in Requirement.objects.prefetch_related("options"):
        earned = points.get(req.pk, 0)
        progress.append(
            RequirementProgress(
                requirement=req,
                points_earned=earned,
                complete=earned >= req.points_needed,
            )
        )
    apply_tier_locks(progress)
    return progress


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


def completed_count(progress):
    return sum(1 for p in progress if p.complete)


def is_cleared_to_graduate(progress):
    """True when every requirement is complete. Calculated, never stored."""
    return bool(progress) and all(p.complete for p in progress)
