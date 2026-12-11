from collections import defaultdict

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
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
    """All pending submissions. Placeholder until Phase 4."""
    return render(request, "tracker/review_queue.html")
