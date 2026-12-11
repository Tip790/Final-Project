from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Requirement, RequirementOption, Submission


class RequirementOptionInline(admin.TabularInline):
    model = RequirementOption
    extra = 0
    fields = ("name", "points")


@admin.register(Requirement)
class RequirementAdmin(admin.ModelAdmin):
    list_display = ("name", "tier", "points_needed")
    list_editable = ("tier", "points_needed")
    ordering = ("tier", "pk")
    inlines = (RequirementOptionInline,)


@admin.register(RequirementOption)
class RequirementOptionAdmin(admin.ModelAdmin):
    list_display = ("name", "requirement", "points")
    list_filter = ("requirement",)
    list_select_related = ("requirement",)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "option",
        "status",
        "staff_credit",
        "reviewed_by",
        "created_at",
    )
    list_filter = ("status", "staff_credit", "option__requirement")
    search_fields = (
        "student__username",
        "student__first_name",
        "student__last_name",
    )
    list_select_related = ("student", "option__requirement", "reviewed_by")
    raw_id_fields = ("student", "reviewed_by")
    # Files are never served from public media URLs, so the upload is shown as
    # a link to the authenticated file view instead of an editable file field.
    fields = (
        "student",
        "option",
        "status",
        "staff_credit",
        "note",
        "proof_file",
        "feedback",
        "reviewed_by",
        "reviewed_at",
        "created_at",
    )
    readonly_fields = ("proof_file", "created_at")

    @admin.display(description="File")
    def proof_file(self, obj):
        if not obj.pk or not obj.file:
            return "-"
        url = reverse("tracker:submission_file", args=[obj.pk])
        return format_html('<a href="{}" target="_blank">Open file</a>', url)
