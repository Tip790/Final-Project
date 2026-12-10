from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import SignupForm


@login_required
def home(request):
    """Send each role to its landing page. Login redirects here too (LOGIN_REDIRECT_URL)."""
    if request.user.is_staff:
        return redirect("tracker:review_queue")
    return redirect("tracker:my_tracker")


def signup(request):
    """Create a Student account, log them in, and send them to their tracker."""
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})
