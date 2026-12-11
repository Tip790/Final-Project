from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import staff_required

from . import progress as rules
from .forms import SubmissionForm
from .models import RequirementOption, Submission


def tracker_context(student):
    """Template context for the tracker grid, shared by student and staff pages.

    Each progress item also gets `can_submit`, `submit_reason` (from the rules
    module) and `submissions` (the student's submissions for that requirement).
    """
    progress = rules.student_progress(student)
    by_requirement = defaultdict(list)
    for sub in student.submissions.select_related("option"):
        by_requirement[sub.option.requirement_id].append(sub)
    for item in progress:
        item.can_submit, item.submit_reason = rules.submit_eligibility(item)
        item.submissions = by_requirement[item.requirement.pk]
    return {
        "student": student,
        "progress": progress,
        "completed_count": rules.completed_count(progress),
        "total_count": len(progress),
        "cleared_to_graduate": rules.is_cleared_to_graduate(progress),
    }


def render_tracker(request, **extra):
    """The student's tracker: just the grid for HTMX, otherwise the full page."""
    template = (
        "tracker/partials/tracker_grid.html"
        if request.htmx
        else "tracker/my_tracker.html"
    )
    return render(request, template, tracker_context(request.user) | extra)


def tracker_updated(request):
    """After a successful change: the re-rendered grid for HTMX, else a redirect."""
    if request.htmx:
        return render_tracker(request)
    return redirect("tracker:my_tracker")


@login_required
def my_tracker(request):
    """The logged-in student's own tracker. The student comes from request.user."""
    return render_tracker(request)


@require_POST
@login_required
def submit_proof(request, pk):
    """Submit proof toward one option. Refused with a reason when not eligible.

    A refused card shows no form, so the reason goes in an alert above the grid.
    """
    option = get_object_or_404(RequirementOption, pk=pk)
    allowed, reason = rules.can_submit(request.user, option)
    if not allowed:
        return render_tracker(request, submit_error=f"{option.name}: {reason}")
    form = SubmissionForm(request.POST, request.FILES)
    if form.is_valid():
        submission = form.save(commit=False)
        submission.student = request.user
        submission.option = option
        submission.save()
        return tracker_updated(request)
    return render_tracker(request, submit_form=form, submit_option_id=option.pk)


@require_POST
@login_required
def withdraw_submission(request, pk):
    """Withdraw one of the student's own pending submissions, removing its file.

    Anything else (reviewed, or another student's) is a 404.
    """
    submission = get_object_or_404(
        Submission, pk=pk, student=request.user, status=Submission.Status.PENDING
    )
    if submission.file:
        submission.file.delete(save=False)
    submission.delete()
    return tracker_updated(request)


@login_required
def submission_file(request, pk):
    """Serve a submission's file to its owner or staff.

    Everyone else, and submissions with no file, get a 404 so the app never
    confirms that a file exists.
    """
    submission = get_object_or_404(Submission, pk=pk)
    allowed = request.user.is_staff or submission.student_id == request.user.pk
    if not allowed or not submission.file:
        raise Http404
    return FileResponse(submission.file.open("rb"))


@staff_required
def review_queue(request):
    """Every pending submission from active students, oldest first."""
    submissions = (
        Submission.objects.filter(
            status=Submission.Status.PENDING, student__is_active=True
        )
        .select_related("student", "option__requirement")
        .order_by("created_at", "pk")
    )
    return render(request, "tracker/review_queue.html", {"submissions": submissions})


def queue_updated(request):
    """After a review: an empty response for HTMX (removing the row), else a redirect."""
    if request.htmx:
        return HttpResponse("")
    return redirect("tracker:review_queue")


def queue_refused(request, submission, reason):
    """A refused review: the row again with the reason for HTMX, else a message."""
    if request.htmx:
        return render(
            request,
            "tracker/partials/queue_row.html",
            {"sub": submission, "row_error": reason},
        )
    messages.error(request, reason)
    return redirect("tracker:review_queue")


@require_POST
@staff_required
def approve_submission(request, pk):
    """Approve a pending submission with optional feedback for the student.

    Records the reviewer and time. Refused, with the reason, while its tier is locked.
    """
    submission = get_object_or_404(Submission, pk=pk, status=Submission.Status.PENDING)
    allowed, reason = rules.can_approve(submission)
    if not allowed:
        return queue_refused(request, submission, reason)
    feedback = request.POST.get("feedback", "").strip()
    record_review(submission, Submission.Status.APPROVED, request.user, feedback)
    return queue_updated(request)


@require_POST
@staff_required
def reject_submission(request, pk):
    """Reject a pending submission with optional feedback for the student."""
    submission = get_object_or_404(Submission, pk=pk, status=Submission.Status.PENDING)
    feedback = request.POST.get("feedback", "").strip()
    record_review(submission, Submission.Status.REJECTED, request.user, feedback)
    return queue_updated(request)


def record_review(submission, status, reviewer, feedback=""):
    """Set a reviewed status and record who reviewed it and when."""
    submission.status = status
    submission.reviewed_by = reviewer
    submission.reviewed_at = timezone.now()
    submission.feedback = feedback
    submission.save(update_fields=["status", "reviewed_by", "reviewed_at", "feedback"])
