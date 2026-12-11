from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from tracker.models import Requirement, RequirementOption, Submission

DEMO_PASSWORD = "honors-demo-pass"

# (name, tier, points_needed, description, [(option name, points), ...])
REQUIREMENTS = [
    (
        "Intro to Honors Seminar",
        1,
        1,
        (
            "Complete the Intro to Honors Seminar. Upload your transcript or "
            "schedule showing the course."
        ),
        [("Intro to Honors Seminar course", 1)],
    ),
    (
        "Honors Distinction Path",
        2,
        2,
        (
            "Earn 2 points from any mix of the options below. Upload a transcript, "
            "a confirmation email, or a supervisor's letter."
        ),
        [
            ("Honors core class", 1),
            ("Foreign language course", 1),
            ("Service project", 2),
            ("Study abroad / high-impact experience", 2),
        ],
    ),
    (
        "Honors Seminar Courses",
        2,
        2,
        "Complete two Honors Seminar courses. Submit each course separately.",
        [("Honors Seminar course", 1)],
    ),
    (
        "Mock Interview or Presentation",
        2,
        1,
        (
            "Complete a mock interview or give a presentation. Upload the "
            "confirmation email or the event program."
        ),
        [("Mock interview", 1), ("Presentation", 1)],
    ),
    (
        "Honors Capstone",
        3,
        1,
        (
            "Complete the Honors Capstone course. Upload your transcript or "
            "final project approval."
        ),
        [("Honors Capstone course", 1)],
    ),
]

# (username, first, last, is_staff, is_superuser)
DEMO_ACCOUNTS = [
    ("student", "Sam", "Student", False, False),
    ("staff", "Stacy", "Staff", True, False),
    ("admin", "Avery", "Admin", True, True),
]

# (option name, status, note) for the demo student.
SAMPLE_SUBMISSIONS = [
    (
        "Intro to Honors Seminar course",
        Submission.Status.APPROVED,
        "Took HONR 1100 in Fall 2025.",
    ),
    (
        "Honors core class",
        Submission.Status.APPROVED,
        "Honors English Composition, Spring 2026.",
    ),
    (
        "Foreign language course",
        Submission.Status.PENDING,
        "Spanish 1411, finished Fall 2026.",
    ),
    (
        "Honors Seminar course",
        Submission.Status.PENDING,
        "Honors Seminar: Ethics in Tech.",
    ),
]


class Command(BaseCommand):
    help = "Create the honors requirements, options, demo accounts and sample submissions. Safe to run more than once."

    @transaction.atomic
    def handle(self, *args, **options):
        options_by_name = self.seed_requirements()
        users = self.seed_accounts()
        self.seed_submissions(users["student"], users["staff"], options_by_name)
        self.stdout.write(
            self.style.SUCCESS(
                "Seed complete. Demo accounts: student, staff, admin "
                f"(password: {DEMO_PASSWORD})"
            )
        )

    def seed_requirements(self):
        options_by_name = {}
        for name, tier, points_needed, description, opts in REQUIREMENTS:
            req, _ = Requirement.objects.get_or_create(
                name=name,
                defaults={
                    "tier": tier,
                    "points_needed": points_needed,
                    "description": description,
                },
            )
            for opt_name, points in opts:
                option, _ = RequirementOption.objects.get_or_create(
                    requirement=req, name=opt_name, defaults={"points": points}
                )
                options_by_name[opt_name] = option
        return options_by_name

    def seed_accounts(self):
        User = get_user_model()
        users = {}
        for username, first, last, is_staff, is_superuser in DEMO_ACCOUNTS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "is_staff": is_staff,
                    "is_superuser": is_superuser,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            users[username] = user
        return users

    def seed_submissions(self, student, reviewer, options_by_name):
        for opt_name, status, note in SAMPLE_SUBMISSIONS:
            reviewed = status == Submission.Status.APPROVED
            Submission.objects.get_or_create(
                student=student,
                option=options_by_name[opt_name],
                status=status,
                note=note,
                defaults={
                    "reviewed_by": reviewer if reviewed else None,
                    "reviewed_at": timezone.now() if reviewed else None,
                },
            )
