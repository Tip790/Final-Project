import pytest

from tracker.models import Requirement, RequirementOption, Submission

# name, tier, points_needed, [(option name, points), ...] — mirrors the PRD table.
REQUIREMENTS = [
    ("Intro to Honors Seminar", 1, 1, [("Intro to Honors Seminar course", 1)]),
    (
        "Honors Distinction Path",
        2,
        2,
        [
            ("Honors core class", 1),
            ("Foreign language course", 1),
            ("Service project", 2),
            ("Study abroad / high-impact experience", 2),
        ],
    ),
    ("Honors Seminar Courses", 2, 2, [("Honors Seminar course", 1)]),
    (
        "Mock Interview or Presentation",
        2,
        1,
        [("Mock interview", 1), ("Presentation", 1)],
    ),
    ("Honors Capstone", 3, 1, [("Honors Capstone course", 1)]),
]


@pytest.fixture
def program(db):
    """The five requirements and their options. Returns {option name: option}."""
    options = {}
    for name, tier, points_needed, opts in REQUIREMENTS:
        req = Requirement.objects.create(
            name=name, tier=tier, points_needed=points_needed
        )
        for opt_name, points in opts:
            options[opt_name] = RequirementOption.objects.create(
                requirement=req, name=opt_name, points=points
            )
    return options


@pytest.fixture
def submit(program):
    """Create a submission: submit(student, "Option name", status="approved")."""

    def _submit(student, option_name, status=Submission.Status.APPROVED):
        return Submission.objects.create(
            student=student, option=program[option_name], status=status
        )

    return _submit


# Approved options that complete every requirement, Capstone last.
ALL_COMPLETE = [
    "Intro to Honors Seminar course",
    "Service project",
    "Honors Seminar course",
    "Honors Seminar course",
    "Presentation",
    "Honors Capstone course",
]
