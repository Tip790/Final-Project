from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.decorators import staff_required

from . import progress as rules


def tracker_context(student):
    """Template context for the tracker grid, shared by student and staff pages."""
    progress = rules.student_progress(student)
    return {
        "progress": progress,
        "completed_count": rules.completed_count(progress),
        "total_count": len(progress),
        "cleared_to_graduate": rules.is_cleared_to_graduate(progress),
    }


@login_required
def my_tracker(request):
    """The logged-in student's own tracker. The student comes from request.user."""
    return render(request, "tracker/my_tracker.html", tracker_context(request.user))


@staff_required
def review_queue(request):
    """All pending submissions. Placeholder until Phase 4."""
    return render(request, "tracker/review_queue.html")
