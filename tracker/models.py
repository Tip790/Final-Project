from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

ALLOWED_EXTENSIONS = ("pdf", "png", "jpg", "jpeg")
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def submission_upload_to(instance, filename):
    """Store uploads under a random, unguessable name, keeping the extension."""
    return f"submissions/{uuid4().hex}{Path(filename).suffix.lower()}"


def validate_file_size(file):
    if file.size > MAX_UPLOAD_BYTES:
        raise ValidationError("Files must be 5 MB or smaller.")


class Requirement(models.Model):
    """A graduation requirement, completed by earning `points_needed` points."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    tier = models.PositiveSmallIntegerField()
    points_needed = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ("tier", "pk")

    def __str__(self):
        return self.name


class RequirementOption(models.Model):
    """One way of meeting a requirement. Each approved submission earns `points`."""

    requirement = models.ForeignKey(
        Requirement, on_delete=models.PROTECT, related_name="options"
    )
    name = models.CharField(max_length=100)
    points = models.PositiveSmallIntegerField()
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Submission",
        through_fields=("option", "student"),
        related_name="options",
        blank=True,
    )

    class Meta:
        ordering = ("requirement", "pk")
        constraints = (
            models.UniqueConstraint(
                fields=["requirement", "name"], name="unique_option_per_requirement"
            ),
        )

    def __str__(self):
        return f"{self.requirement.name}: {self.name}"


class Submission(models.Model):
    """A student's proof toward an option; the through model of option <-> student."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        UNDONE = "undone", "Undone"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    option = models.ForeignKey(
        RequirementOption, on_delete=models.PROTECT, related_name="submissions"
    )
    file = models.FileField(
        upload_to=submission_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_EXTENSIONS),
            validate_file_size,
        ],
    )
    note = models.TextField(blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    feedback = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_submissions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    staff_credit = models.BooleanField(default=False)

    class Meta:
        ordering = ("created_at", "pk")

    def __str__(self):
        return f"{self.student} - {self.option} ({self.status})"
