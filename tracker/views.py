from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.decorators import staff_required


@login_required
def my_tracker(request):
    """The logged-in student's own tracker. Placeholder until Phase 2."""
    return render(request, "tracker/my_tracker.html")


@staff_required
def review_queue(request):
    """All pending submissions. Placeholder until Phase 4."""
    return render(request, "tracker/review_queue.html")
