import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command

from tracker.management.commands.seed import DEMO_PASSWORD
from tracker.models import Requirement, RequirementOption, Submission


def row_counts():
    return {
        "requirements": Requirement.objects.count(),
        "options": RequirementOption.objects.count(),
        "users": get_user_model().objects.count(),
        "approved": Submission.objects.filter(status="approved").count(),
        "pending": Submission.objects.filter(status="pending").count(),
        "submissions": Submission.objects.count(),
    }


@pytest.mark.django_db
def test_running_seed_twice_creates_no_duplicates():
    call_command("seed")
    first = row_counts()

    call_command("seed")
    second = row_counts()

    assert first["requirements"] == 5
    assert first["options"] == 9
    assert first["users"] == 3
    assert first["approved"] > 0
    assert first["pending"] > 0
    assert second == first


@pytest.mark.django_db
def test_seed_creates_the_prd_requirements_and_options():
    call_command("seed")

    table = {
        r.name: (r.tier, r.points_needed, {o.name: o.points for o in r.options.all()})
        for r in Requirement.objects.prefetch_related("options")
    }
    assert table == {
        "Intro to Honors Seminar": (1, 1, {"Intro to Honors Seminar course": 1}),
        "Honors Distinction Path": (
            2,
            2,
            {
                "Honors core class": 1,
                "Foreign language course": 1,
                "Service project": 2,
                "Study abroad / high-impact experience": 2,
            },
        ),
        "Honors Seminar Courses": (2, 2, {"Honors Seminar course": 1}),
        "Mock Interview or Presentation": (
            2,
            1,
            {"Mock interview": 1, "Presentation": 1},
        ),
        "Honors Capstone": (3, 1, {"Honors Capstone course": 1}),
    }


@pytest.mark.django_db
def test_seed_creates_demo_accounts_with_each_role():
    call_command("seed")
    User = get_user_model()

    student = User.objects.get(username="student")
    staff = User.objects.get(username="staff")
    admin = User.objects.get(username="admin")
    assert (student.is_staff, student.is_superuser) == (False, False)
    assert (staff.is_staff, staff.is_superuser) == (True, False)
    assert (admin.is_staff, admin.is_superuser) == (True, True)
    assert student.check_password(DEMO_PASSWORD)


@pytest.mark.django_db
def test_seed_does_not_overwrite_admin_edits():
    call_command("seed")
    Requirement.objects.filter(name="Honors Capstone").update(points_needed=3)

    call_command("seed")
    assert Requirement.objects.get(name="Honors Capstone").points_needed == 3
