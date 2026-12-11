from collections import defaultdict
from dataclasses import dataclass

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.vary import vary_on_headers

from accounts.decorators import staff_required

from . import progress as rules
from .forms import StaffCreditForm, SubmissionForm
from .models import Requirement, RequirementOption, Submission

User = get_user_model()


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


def render_tracker(request, student=None, **extra):
    """A tracker: just the grid for HTMX, otherwise the full page.

    With no `student`, it is the logged-in student's own tracker. With one, it
    is the staff detail page for that student.
    """
    page = "tracker/student_detail.html" if student else "tracker/my_tracker.html"
    template = "tracker/partials/tracker_grid.html" if request.htmx else page
    context = tracker_context(student or request.user)
    return render(request, template, context | {"staff_view": bool(student)} | extra)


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

    A refused requirement shows no form, so the reason goes in an alert above the grid.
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
    return render_tracker(
        request,
        submit_form=form,
        submit_option_id=option.pk,
        submit_requirement_id=option.requirement_id,
    )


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


def active_student(pk):
    """An active Student (not staff) by pk, or a 404."""
    return get_object_or_404(User, pk=pk, is_active=True, is_staff=False)


@staff_required
def student_detail(request, pk):
    """A student's tracker grid with staff actions and out-of-order flags."""
    return render_tracker(request, student=active_student(pk))


@require_POST
@staff_required
def add_credit(request, pk):
    """Add already-approved credit on a student's behalf, with a required note.

    Refused, with the reason above the grid, while the option's tier is locked.
    """
    student = active_student(pk)
    form = StaffCreditForm(request.POST)
    valid = form.is_valid()
    option = form.cleaned_data.get("option")
    # Reopen the credit form on the card it came from, keeping what was typed.
    refused = {
        "credit_form": form,
        "credit_requirement_id": option.requirement_id if option else None,
    }
    if not valid:
        return render_tracker(request, student=student, **refused)
    allowed, reason = rules.can_add_credit(student, option)
    if not allowed:
        return render_tracker(request, student=student, credit_error=reason, **refused)
    Submission.objects.create(
        student=student,
        option=option,
        note=form.cleaned_data["note"],
        status=Submission.Status.APPROVED,
        staff_credit=True,
        reviewed_by=request.user,
        reviewed_at=timezone.now(),
    )
    return student_updated(request, student)


@dataclass
class StudentRow:
    """One line of the staff student list."""

    student: object
    completed: set  # pks of the requirements this student has completed
    pending_count: int = 0


STUDENTS_PER_PAGE = 20


@staff_required
@vary_on_headers("HX-Request")
def student_list(request):
    """Active students with their progress: search, filter, sort, 20 per page.

    Everything is in the query string, so it works as a plain GET form. For
    HTMX (not a history restore) only the results table is returned.
    """
    query = request.GET.get("q", "").strip()
    pending_only = bool(request.GET.get("pending"))
    missing = request.GET.get("missing", "")
    missing = int(missing) if missing.isdigit() else None
    sort = "progress" if request.GET.get("sort") == "progress" else "username"

    students = User.objects.filter(is_active=True, is_staff=False)
    if query:
        students = students.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )
    if pending_only:
        students = students.filter(
            submissions__status=Submission.Status.PENDING
        ).distinct()
    students = list(students.order_by("username"))

    completed = rules.completed_requirements_by_student(students)
    pending_counts = dict(
        Submission.objects.filter(
            student__in=students, status=Submission.Status.PENDING
        )
        .values_list("student")
        .annotate(n=Count("pk"))
    )
    rows = [
        StudentRow(s, completed[s.pk], pending_counts.get(s.pk, 0)) for s in students
    ]
    if missing is not None:
        rows = [row for row in rows if missing not in row.completed]
    if sort == "progress":
        # Most requirements completed first; sorted() is stable, so ties stay A-Z.
        rows = sorted(rows, key=lambda row: len(row.completed), reverse=True)

    requirements = list(Requirement.objects.all())
    context = {
        "page_obj": Paginator(rows, STUDENTS_PER_PAGE).get_page(
            request.GET.get("page")
        ),
        "requirements": requirements,
        "total_requirements": len(requirements),
        "q": query,
        "pending_only": pending_only,
        "missing": missing,
        "sort": sort,
    }
    partial = request.htmx and not request.htmx.history_restore_request
    template = (
        "tracker/partials/student_results.html"
        if partial
        else "tracker/student_list.html"
    )
    return render(request, template, context)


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


def from_student_page(request):
    """Review forms on a student's detail page post `return_to=student`."""
    return request.POST.get("return_to") == "student"


def reviewed(request, submission):
    """After a successful review, go back to wherever it was made."""
    if from_student_page(request):
        return student_updated(request, submission.student)
    return queue_updated(request)


def review_refused(request, submission, reason):
    """A refused review, shown wherever it was made."""
    if not from_student_page(request):
        return queue_refused(request, submission, reason)
    if request.htmx:
        return render_tracker(request, student=submission.student, review_error=reason)
    messages.error(request, reason)
    return redirect("tracker:student_detail", pk=submission.student_id)


@require_POST
@staff_required
def approve_submission(request, pk):
    """Approve a pending submission with optional feedback for the student.

    Records the reviewer and time. Refused, with the reason, while its tier is locked.
    """
    submission = get_object_or_404(Submission, pk=pk, status=Submission.Status.PENDING)
    allowed, reason = rules.can_approve(submission)
    if not allowed:
        return review_refused(request, submission, reason)
    feedback = request.POST.get("feedback", "").strip()
    record_review(submission, Submission.Status.APPROVED, request.user, feedback)
    return reviewed(request, submission)


@require_POST
@staff_required
def reject_submission(request, pk):
    """Reject a pending submission with optional feedback for the student."""
    submission = get_object_or_404(Submission, pk=pk, status=Submission.Status.PENDING)
    feedback = request.POST.get("feedback", "").strip()
    record_review(submission, Submission.Status.REJECTED, request.user, feedback)
    return reviewed(request, submission)


def student_updated(request, student):
    """After a staff change on a student's page: the re-rendered grid for HTMX,
    else a redirect back to that page."""
    if request.htmx:
        return render_tracker(request, student=student)
    return redirect("tracker:student_detail", pk=student.pk)


@require_POST
@staff_required
def undo_submission(request, pk):
    """Undo an approval to correct a mistake: the status becomes "undone".

    Records the reviewer and time and keeps any feedback. Only approved
    submissions of active students can be undone; anything else is a 404.
    """
    submission = get_object_or_404(
        Submission, pk=pk, status=Submission.Status.APPROVED, student__is_active=True
    )
    record_review(submission, Submission.Status.UNDONE, request.user)
    return student_updated(request, submission.student)


def record_review(submission, status, reviewer, feedback=None):
    """Set a reviewed status and record who reviewed it and when.

    `feedback=None` keeps the existing feedback.
    """
    submission.status = status
    submission.reviewed_by = reviewer
    submission.reviewed_at = timezone.now()
    fields = ["status", "reviewed_by", "reviewed_at"]
    if feedback is not None:
        submission.feedback = feedback
        fields.append("feedback")
    submission.save(update_fields=fields)
