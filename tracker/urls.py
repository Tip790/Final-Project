from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("tracker/", views.my_tracker, name="my_tracker"),
    path("tracker/options/<int:pk>/submit/", views.submit_proof, name="submit_proof"),
    path(
        "tracker/submissions/<int:pk>/withdraw/",
        views.withdraw_submission,
        name="withdraw_submission",
    ),
    path("submissions/<int:pk>/file/", views.submission_file, name="submission_file"),
    path("staff/queue/", views.review_queue, name="review_queue"),
    path(
        "staff/submissions/<int:pk>/approve/",
        views.approve_submission,
        name="approve_submission",
    ),
    path(
        "staff/submissions/<int:pk>/reject/",
        views.reject_submission,
        name="reject_submission",
    ),
]
